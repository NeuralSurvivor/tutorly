import duckdb
from platformdirs import user_cache_path, user_config_path, user_data_path

from tutorly import APP

_cache_path = user_cache_path(APP)
_config_path = user_config_path(APP)
_data_path = user_data_path(APP)


def get_conn():
    return duckdb.connect(_data_path / "db.duck")


def db_init():
    try:
        conn = get_conn()
        conn.execute("INSTALL vss; LOAD vss;")
        conn.execute("CREATE SEQUENCE IF NOT EXISTS session_id_seq START 1")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id INTEGER PRIMARY KEY DEFAULT nextval('session_id_seq'),
                session_name VARCHAR UNIQUE NOT NULL
            )
        """)
        conn.close()
        return True, None
    except Exception as e:
        return False, e
