from tutorly.cli import CLI
from tutorly.db import db_init


def main() -> None:
    db_init()
    CLI()
