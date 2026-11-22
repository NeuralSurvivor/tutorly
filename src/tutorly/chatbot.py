from openai import OpenAI

from tutorly.db import get_conn
from tutorly.session_manager import SessionManager


class chatbot:
    def __init__(self, session_name: str, config: dict):
        self.client = OpenAI()
        self.conn = get_conn()
        self.session_manager = SessionManager()
        self.session_manager.set_session(session_name)
        self.config = config

    def run(self):
        messages = self.session_manager.get_history()
        while True:
            prompt = input("> ")
            if prompt.strip() == "/q":
                print("Bye Bye!!!")
                break
            reply = self.client.chat.completions.create(messages=messages)
            msg = reply.choices[0].message
            messages.append(msg)
            self.session_manager.add_message(msg)
