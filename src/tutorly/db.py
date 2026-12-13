import duckdb
from platformdirs import user_data_path

from tutorly.constants import APP

_data_path = user_data_path(APP)


def get_conn():
    _data_path.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(_data_path / "db.duck")
    conn.execute("INSTALL vss; LOAD vss;")
    conn.execute("SET hnsw_enable_experimental_persistence = true;")
    return conn


def db_init():
    try:
        conn = get_conn()
        conn.execute("CREATE SEQUENCE IF NOT EXISTS session_id_seq START 1")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id INTEGER PRIMARY KEY DEFAULT nextval('session_id_seq'),
                session_name VARCHAR UNIQUE NOT NULL
            )
        """)
        conn.execute("CREATE SEQUENCE IF NOT EXISTS chunk_id_seq START 1")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id        BIGINT PRIMARY KEY DEFAULT nextval('chunk_id_seq'),
                source    VARCHAR NOT NULL,
                chunk_idx INTEGER NOT NULL,
                text      VARCHAR NOT NULL,
                headings  VARCHAR[],
                page_nos  INTEGER[],
                meta      JSON
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS chunks_source_idx ON chunks(source)")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS embedding_meta (
                model VARCHAR,
                dim   INTEGER
            )
        """)
        conn.close()
        return True, None
    except Exception as e:
        return False, e
    finally:
        if conn is not None:
            conn.close()
