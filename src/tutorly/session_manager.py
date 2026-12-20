import json
import os
import shutil

import duckdb
from platformdirs import user_data_path

from tutorly.constants import APP
from tutorly.db import get_conn
from tutorly.document_manager import DocumentManager

_data_path = user_data_path(APP)


class SessionManager:
    def __init__(self, doc_manager: DocumentManager | None = None):
        self.conn = get_conn()
        self.doc_manager = doc_manager
        self.session_name = None
        self.json_file_path = None
        self.session_id = None
        self.data = None

    def _get_session_json(self) -> dict:
        with open(self.json_file_path) as f:
            data = json.load(f)
        return data

    def _set_session_json(self):
        # write to a temp file then swap, so an interrupt can't corrupt the session
        tmp = self.json_file_path.with_suffix(".json.tmp")
        with open(tmp, "w") as f:
            json.dump(self.data, f)
        os.replace(tmp, self.json_file_path)

    def create(self, session_name: str):
        session_dir = _data_path / "sessions" / session_name
        try:
            self.conn.execute("BEGIN")
            self.conn.execute(
                "INSERT INTO sessions (session_name) VALUES (?)", [session_name]
            )
            session_dir.mkdir(parents=True, exist_ok=True)
            with open(session_dir / "session.json", "w") as f:
                json.dump({"messages": [], "documents": []}, f)
            self.conn.execute("COMMIT")
        except duckdb.ConstraintException:
            self.conn.execute("ROLLBACK")
            return "session name already exists"
        except Exception as e:
            self.conn.execute("ROLLBACK")
            return str(e)
        return "session successfully created"

    def delete(self, session_name: str):
        try:
            exists = self.conn.execute(
                "SELECT 1 FROM sessions WHERE session_name = ?", [session_name]
            ).fetchone()
            if not exists:
                return "session does not exist"

            self.conn.execute(
                "DELETE FROM sessions WHERE session_name = ?", [session_name]
            )

            session_dir = _data_path / f"sessions/{session_name}"
            if session_dir.exists():
                shutil.rmtree(session_dir)
        except Exception as e:
            return str(e)
        return "session successfully deleted"

    def list_sessions(self):
        rows = self.conn.execute(
            "SELECT session_name FROM sessions ORDER BY session_name"
        ).fetchall()
        return [r[0] for r in rows]

    _MSG_KEYS = ("role", "content", "tool_calls", "tool_call_id", "name")

    @classmethod
    def _clean(cls, msg) -> dict:
        """Keep only fields every chat-completions API accepts (drops null /
        provider-specific extras such as audio, refusal, annotations)."""
        if not isinstance(msg, dict):
            msg = msg.model_dump(exclude_none=True)
        out = {k: v for k, v in msg.items() if k in cls._MSG_KEYS and v is not None}
        if out.get("role") == "assistant" and "content" not in out:
            out["content"] = ""
        return out

    def get_history(self):
        # also cleans sessions saved by the old version
        return [self._clean(m) for m in self.data["messages"]]

    def add_message(self, msg):
        self.add_messages([msg])

    def add_messages(self, msgs):
        """Persist several messages in a single write."""
        self.data["messages"].extend(self._clean(m) for m in msgs)
        self._set_session_json()

    def _prune_missing_documents(self):
        docs = self.data.setdefault("documents", [])
        kept = [d for d in docs if self.doc_manager.has_document(d)]
        if len(kept) != len(docs):
            self.data["documents"] = kept
            self._set_session_json()

    def list_documents(self):
        return list(self.data["documents"])

    def add_document(self, name: str):
        if not self.doc_manager.has_document(name):
            return f"document '{name}' does not exist"
        if name in self.data["documents"]:
            return f"document '{name}' is already in this session"
        self.data["documents"].append(name)
        self._set_session_json()
        return "document added to session"

    def remove_document(self, name: str):
        if name not in self.data["documents"]:
            return f"document '{name}' is not in this session"
        self.data["documents"].remove(name)
        self._set_session_json()
        return "document removed from session"

    def set_session(self, session_name: str):
        row = self.conn.execute(
            "SELECT session_id FROM sessions WHERE session_name = ?", [session_name]
        ).fetchone()
        if row is None:
            return False
        self.session_name = session_name
        self.session_id = row[0]
        self.json_file_path = _data_path / f"sessions/{self.session_name}/session.json"
        self.data = self._get_session_json()
        self._prune_missing_documents()
        return True