import json
import os
import shutil

import duckdb
from platformdirs import user_data_path

from tutorly.constants import APP
from tutorly.db import get_conn

_data_path = user_data_path(APP)


class SessionManager:
    def __init__(self):
        self.conn = get_conn()
        self.session_name = None
        self.json_file_path = None
        self.session_id = None
        self.data = None

    def _get_session_json(self) -> dict:
        with open(self.json_file_path) as f:
            data = json.load(f)
        return data

    def _set_session_json(self):
        with open(self.json_file_path, "w") as f:
            json.dump(self.data, f)

    def create(self, session_name: str):
        session_dir = _data_path / "sessions" / session_name
        try:
            self.conn.execute("BEGIN")
            self.conn.execute(
                "INSERT INTO sessions (session_name) VALUES (?)", [session_name]
            )
            session_dir.mkdir(parents=True, exist_ok=True)
            with open(session_dir / "session.json", "w") as f:
                json.dump({"messages": []}, f)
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

    def get_history(self):
        return self.data["messages"]

    def add_message(self, msg):
        self.data["messages"].append(msg.model_dump())
        self._set_session_json()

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
        return True
