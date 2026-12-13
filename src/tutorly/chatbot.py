import os

from openai import OpenAI

from tutorly.constants import SYSTEM_PROMPT
from tutorly.db import get_conn
from tutorly.session_manager import SessionManager


class chatbot:
    def __init__(self, sm: SessionManager):
        self.client = OpenAI(
            base_url=os.environ.get("TUTORLY_BASE_URL"),
            api_key=os.environ.get("TUTORLY_API_KEY"),
        )
        self.conn = get_conn()
        self.sm = sm

    def run(self):
        messages = self.sm.get_history()
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
        MODEL_NAME = os.environ.get("TUTORLY_MODEL")
        while True:
            prompt = input("You: ")
            if prompt.strip() == "/q":
                print("Bye Bye!!!")
                break
            messages.append({"role": "user", "content": prompt})
            reply = self.client.chat.completions.create(
                messages=messages, model=MODEL_NAME
            )
            msg = reply.choices[0].message
            messages.append(msg)
            self.sm.add_message(msg)
            print(f"Assistant: {msg.content}")
