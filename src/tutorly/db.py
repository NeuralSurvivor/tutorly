import duckdb
from platformdirs import user_data_path

from tutorly.constants import APP

_data_path = user_data_path(APP)


def get_conn():
    _data_path.mkdir(parents=True, exist_ok=True)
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
