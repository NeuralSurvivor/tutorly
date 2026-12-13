from tutorly.chatbot import chatbot
from tutorly.cli import CLI
from tutorly.db import db_init
from tutorly.session_manager import SessionManager


def main() -> None:
    db_init()
    cli = CLI()
