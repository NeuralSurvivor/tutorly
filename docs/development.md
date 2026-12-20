# Development

Notes for working on Tutorly itself. For how the pieces fit together, see [Architecture](architecture.md).

## Setup

```bash
git clone https://github.com/NeuralSurvivor/tutorly
cd tutorly
uv sync                     # creates a virtual environment with locked dependencies
uv run tutorly --help
```

Set the [environment variables](configuration.md) in your shell, or use `uv run --env-file .env tutorly ...`.

Requirements: Python 3.13+, uv.

## Project layout

```
tutorly/
├── pyproject.toml          # metadata, dependencies, `tutorly` entry point, uv_build backend
├── uv.lock                 # locked dependency versions
├── README.md
├── docs/                   # this documentation
└── src/tutorly/
    ├── __init__.py         # main()
    ├── cli.py
    ├── chatbot.py
    ├── session_manager.py
    ├── document_manager.py
    ├── db.py
    ├── constants.py        # system prompt
    └── env.py
```

The package uses the `src/` layout and the `uv_build` build backend. The command `tutorly` runs `tutorly:main`.

## Common tasks

| Task | Command |
| --- | --- |
| Run from source | `uv run tutorly ...` |
| Install the working copy as a tool | `uv tool install --reinstall .` |
| Add a dependency | `uv add <package>` |
| Build a wheel and sdist | `uv build` |
| Try changes to the tutoring prompt | Edit `constants.py`, see [Customizing the tutor](customizing-the-tutor.md) |

## Testing

The project has no automated tests yet. A practical way to test without spending API calls or downloading models:

- Replace the OpenAI client in `chatbot` and `document_manager` with a small fake class that returns canned chat replies (including a tool call) and fixed-size embedding vectors.
- Point the data directory at a temporary folder by setting `XDG_DATA_HOME` (Linux) before running.
- Drive `main()` by setting `sys.argv` and feeding the chat loop's `input()` from a list.

This exercises session creation, deletion, chat, tool calling and history reload. Anything involving real Docling parsing or the real `vss` download needs a networked run.

## Conventions

- Manager classes return short human-readable strings for the CLI to print; failures that should stop the program are exceptions.
- Database writes that span several statements use a transaction.
- Configuration is read from the environment at the point of use, and checked with `env.py`.

## Known gaps and ideas

These are current limitations and could be good first contributions.

| Area | Gap | Idea |
| --- | --- | --- |
| Sessions | No `session list` command, though `SessionManager.list_sessions()` exists | Add a `list` subcommand |
| Sessions | `session delete` has no confirmation | Add a prompt or `--yes` flag |
| Sessions | Session names are not validated and become folder names | Restrict to a safe character set |
| Sessions | History is sent in full every request | Trim or summarize old turns |
| Documents | `--replace` removes the old copy before the new file is parsed | Convert first, then swap in one transaction |
| Documents | `rename` doesn't check the old name exists and doesn't update sessions | Return an error for unknown names; update `session.json` files |
| Documents | Changing the embedding model is detected by name only | Also compare vector size |
| Chat | No streaming | Use streamed responses |
| Chat | API errors show tracebacks | Catch and print friendly messages |
| Providers | Chat and embeddings share one base URL and key | Separate settings for each |
| Config | No `.env` support | Optionally load one |
| Quality | No automated tests, linting or CI | Add pytest with fake clients; add a linter |
| Project | No license file | Choose and add one |

## Contributing

1. Fork and branch.
2. Keep changes focused and match the existing style.
3. Run through the main flows by hand (or with the fake-client approach above): create a session, add a document, chat with a search, reopen the session.
4. Update the relevant page in `docs/` when behavior changes, and the [CLI reference](cli-reference.md) if commands change.
5. Open a pull request describing what changed and how you tested it.
