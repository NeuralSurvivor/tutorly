import json

from openai import OpenAI
from platformdirs import user_cache_path, user_config_path, user_data_path

from tutorly import APP
from tutorly.db import get_conn

_cache_path = user_cache_path(APP)
_config_path = user_config_path(APP)
_data_path = user_data_path(APP)

_config_file = _config_path / "config.json"

if _config_file.exists():
    with open(_config_file) as f:
        _config = json.load(f)
else:
    _config = {}


class chatbot:
    def __init__(self, session_name:str):
        self.client = OpenAI(**_config.get("chatbot", {}))
        self.conn = get_conn()
        
    def run(self):
        pass
