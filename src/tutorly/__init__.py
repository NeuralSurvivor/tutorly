from tutorly.cli import CLI
from tutorly.db import db_init
from tutorly.env import ConfigError


def main() -> None:
    ok, err = db_init()
    if not ok:
        raise SystemExit(f"Database initialisation failed: {err}")
    try:
        CLI()
    except ConfigError as e:
        raise SystemExit(str(e))
