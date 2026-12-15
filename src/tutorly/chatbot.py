import json
import os

from openai import OpenAI

from tutorly.constants import SYSTEM_PROMPT
from tutorly.db import get_conn
from tutorly.session_manager import SessionManager

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": (
                "Search the documents attached to the current session and "
                "return the most relevant passages with their headings, "
                "page numbers and source document."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "What to look for in the documents.",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of passages to return (default 5).",
                    },
                },
                "required": ["query"],
            },
        },
    }
]


class chatbot:
    def __init__(self, sm: SessionManager):
        self.client = OpenAI(
            base_url=os.environ.get("TUTORLY_BASE_URL"),
            api_key=os.environ.get("TUTORLY_API_KEY"),
        )
        self.conn = get_conn()
        self.sm = sm

    def _search_documents(self, query: str, top_k: int = 5):
        docs = self.sm.list_documents()
        if not docs:
            return "No documents are attached to this session."
        results = self.sm.doc_manager.search(query, top_k=top_k, documents=docs)
        return json.dumps(results, default=str)

    def _run_tool(self, call):
        try:
            args = json.loads(call.function.arguments or "{}")
            if call.function.name == "search_documents":
                return self._search_documents(**args)
            return f"Unknown tool: {call.function.name}"
        except Exception as e:
            return f"Tool error: {e}"

    def _handle_command(self, prompt: str):
        parts = prompt.split(maxsplit=2)
        cmd = parts[0]

        if cmd == "/document":
            action = parts[1] if len(parts) > 1 else ""
            name = parts[2] if len(parts) > 2 else ""

            if action == "list":
                docs = self.sm.list_documents()
                if docs:
                    for d in docs:
                        print(f"- {d}")
                else:
                    print("No documents in this session")
            elif action == "add" and name:
                print(self.sm.add_document(name))
            elif action == "remove" and name:
                print(self.sm.remove_document(name))
            else:
                print(
                    "Usage: /document add <name> | /document remove <name> | /document list"
                )
        else:
            print(f"Unknown command: {cmd}")

    def run(self):
        messages = self.sm.get_history()
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
        MODEL_NAME = os.environ.get("TUTORLY_MODEL")
        while True:
            prompt = input("You: ")
            if prompt.strip() == "/q":
                print("Bye Bye!!!")
                break
            if prompt.strip().startswith("/"):
                self._handle_command(prompt.strip())
                continue
            messages.append({"role": "user", "content": prompt})
            self.sm.add_message({"role": "user", "content": prompt})
            while True:
                reply = self.client.chat.completions.create(
                    messages=messages, model=MODEL_NAME, tools=TOOLS
                )
                msg = reply.choices[0].message
                messages.append(msg)
                self.sm.add_message(msg)
                if not msg.tool_calls:
                    break
                for call in msg.tool_calls:
                    tool_msg = {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": self._run_tool(call),
                    }
                    messages.append(tool_msg)
                    self.sm.add_message(tool_msg)
            print(f"Assistant: {msg.content}")
