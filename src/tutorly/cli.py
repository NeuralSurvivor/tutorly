from argparse import ArgumentParser

from platformdirs import user_data_path

from tutorly.chatbot import chatbot
from tutorly.constants import APP
from tutorly.session_manager import SessionManager

_data_path = user_data_path(APP)


class CLI:
    def __init__(self):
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
        
        args = parser.parse_args()
        args.func(args)

    def create_session(self, args):
        print(self.sm.create(args.name))
        
    def delete_session(self, args):
        print(self.sm.delete(args.name))
    
    def run_session(self, args):
        if self.sm.set_session(args.name):
            chat = chatbot(self.sm)
            chat.run()
        else:
            print("Session does not exist!!!")
