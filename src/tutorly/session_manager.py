import json
import os

import duckdb
from platformdirs import user_cache_path, user_config_path, user_data_path

from tutorly import APP
from tutorly.db import get_conn

_cache_path = user_cache_path(APP)
_config_path = user_config_path(APP)
_data_path = user_data_path(APP)


class SessionManager:
    def __init__(self):
        self.conn = get_conn()
        self.session_name = None
        self.json_file_path = None
        self.session_id = None

    def _get_session_json(self) -> dict:
        with open(self.json_file_path) as f:
            data = json.load(f)
        return data

    def _set_session_json(self, data: dict):
        with open(self.json_file_path, "w") as f:
            json.dump(data, f)

    def create(self, session_name: str):
        try:
            self.conn.execute(
                "INSERT INTO sessions (session_name) VALUES (?)", [session_name]
            )
            os.makedirs(_data_path / f"sessions/{self.session_name}", exist_ok=True)
        except duckdb.ConstraintException:
            return "session name already exists"
        except Exception as e:
            return str(e)
        return "session successfull created"

    def delete(self):
        pass

    def get_history(self):
        pass

    def add_message(self):
        pass

    def set_session(self, session_name: str):
        row = self.conn.execute(
            "SELLECT session_id FROM sessions WHERE session_name = ?", [session_name]
        )
        if row is None:
            return False
        self.session_name = session_name
        self.session_id = row[0]
        self.json_file_path = _data_path / f"sessions/{self.session_name}/session.json"
        return True
