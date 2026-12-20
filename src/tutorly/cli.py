from argparse import ArgumentParser
from pathlib import Path

from platformdirs import user_data_path

from tutorly.chatbot import chatbot
from tutorly.constants import APP
from tutorly.document_manager import DocumentManager
from tutorly.session_manager import SessionManager

_data_path = user_data_path(APP)


class CLI:
    def __init__(self):
        self._dm = None
        self.sm = SessionManager()

        parser = ArgumentParser()
        commands = parser.add_subparsers(dest="commands", required=True)

        session_parser = commands.add_parser("session")
        session_cmds = session_parser.add_subparsers(dest="actions", required=True)

        create_command = session_cmds.add_parser("create")
        create_command.add_argument("name")
        create_command.set_defaults(func=self.create_session)

        delete_command = session_cmds.add_parser("delete")
        delete_command.add_argument("name")
        delete_command.set_defaults(func=self.delete_session)

        run_command = session_cmds.add_parser("run")
        run_command.add_argument("name")
        run_command.set_defaults(func=self.run_session)

        document_parser = commands.add_parser("document")
        document_cmds = document_parser.add_subparsers(dest="actions", required=True)

        add_doc_command = document_cmds.add_parser("add")
        add_doc_command.add_argument("path")
        add_doc_command.add_argument("name")
        add_doc_command.add_argument(
            "--replace", action="store_true", help="Replace if the document exists"
        )
        add_doc_command.set_defaults(func=self.add_document)

        rename_doc_command = document_cmds.add_parser("rename")
        rename_doc_command.add_argument("old")
        rename_doc_command.add_argument("new")
        rename_doc_command.set_defaults(func=self.rename_document)

        remove_doc_command = document_cmds.add_parser("remove")
        remove_doc_command.add_argument("name")
        remove_doc_command.set_defaults(func=self.remove_document)

        list_doc_command = document_cmds.add_parser("list")
        list_doc_command.set_defaults(func=self.list_documents)

        args = parser.parse_args()
        args.func(args)

    @property
    def dm(self) -> DocumentManager:
        # Built lazily: it needs env vars and an embeddings API call, which
        # commands like `session create` / `session delete` don't need.
        if self._dm is None:
            self._dm = DocumentManager()
            self.sm.doc_manager = self._dm
        return self._dm

    def create_session(self, args):
        print(self.sm.create(args.name))

    def delete_session(self, args):
        print(self.sm.delete(args.name))

    def run_session(self, args):
        self.sm.doc_manager = self.dm
        if self.sm.set_session(args.name):
            chat = chatbot(self.sm)
            chat.run()
        else:
            print("Session does not exist!!!")

    def add_document(self, args):
        print(self.dm.add_document(Path(args.path), args.name, replace=args.replace))

    def rename_document(self, args):
        print(self.dm.rename_document(args.old, args.new))

    def remove_document(self, args):
        print(self.dm.remove_document(args.name))

    def list_documents(self, args):
        docs = self.dm.list_documents()
        if not docs:
            print("No documents found")
            return
        for (source,) in docs:
            print(source)
