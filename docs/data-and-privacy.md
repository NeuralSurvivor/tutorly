# Data and privacy

Tutorly keeps your data on your own machine. The exception is the text it must send to the API you configure so the models can work.

## Where data lives

Tutorly stores everything in your user data directory for the app name `tutorly`, chosen by [platformdirs](https://github.com/tox-dev/platformdirs):

| System | Typical location |
| --- | --- |
| Linux | `~/.local/share/tutorly/` (or `$XDG_DATA_HOME/tutorly/`) |
| macOS | `~/Library/Application Support/tutorly/` |
| Windows | Under `%LOCALAPPDATA%`, in a `tutorly` folder |

To print the exact path on your machine, from the project folder:

```bash
uv run python -c "from platformdirs import user_data_path; print(user_data_path('tutorly'))"
```

Inside it:

```
tutorly/
├── db.duck                      # DuckDB database: documents, chunks, embeddings
├── db.duck.wal                  # may appear while the database is in use
└── sessions/
    └── <session-name>/
        └── session.json         # chat history + attached document names
```

DuckDB also keeps its downloaded extensions (the `vss` extension) in its own folder in your home directory, separate from the above.

## What is stored

| Data | Stored in | Notes |
| --- | --- | --- |
| Extracted text of your documents | `db.duck` (`chunks`) | Tutorly stores extracted text, not your original files |
| Document structure metadata | `db.duck` (`chunks.meta`) | Docling's per-chunk metadata, which can include things like the original file name and positions |
| Embedding vectors | `db.duck` (`embeddings`) | Numbers derived from the text |
| Chat history | `session.json` | Includes your messages, the tutor's replies and retrieved passages |
| Your API key | **nowhere** | Read from the environment each run, never written to disk by Tutorly |

## What is sent to your API provider

| When | What is sent |
| --- | --- |
| `document add` | The text of every chunk, to the embeddings endpoint |
| First run after changing the embedding model | The text of all stored chunks again (re-embedding), plus a tiny probe request to learn the vector size |
| Every question you ask | Your question (to embeddings, for search) |
| Every chat turn | The system prompt, the **entire session history** (including retrieved passages) and the tool definition, to the chat endpoint |

If you use OpenAI or another hosted service, that text goes to them and is subject to their terms and retention policy. If you use a local server such as Ollama, it never leaves your computer. See [Model providers](model-providers.md).

If your documents are confidential (exam papers, company files, personal records), prefer a local provider, or check your provider's data policy first.

## Backing up

1. Make sure no Tutorly process is running.
2. Copy the whole data directory (including `db.duck`, and `db.duck.wal` if present).

To restore, put the folder back in the same place. A copy made while Tutorly is running might be inconsistent.

You can back up a single conversation by copying its `session.json`.

## Resetting

| Goal | How |
| --- | --- |
| Delete one conversation | `tutorly session delete <name>` |
| Remove one document | `tutorly document remove <name>` |
| Start completely fresh | Close Tutorly and delete the whole data directory. It is recreated on the next run |

Deleting the data directory removes all documents, embeddings and sessions, with no undo.

## Uninstalling

```bash
uv tool uninstall tutorly
```

This removes the program but leaves your data directory. Delete that folder as well if you want everything gone.
