# Tutorly

A command-line AI tutor that teaches from **your own study material**.

Add your notes, textbooks or slides, start a chat session, and ask questions. Tutorly searches your documents for the relevant passages and guides you toward the answer with hints and small steps, rather than just handing it over.

## Features

- **Tutor, not answer machine.** A built-in teaching prompt makes the model check what you already know, give hints first, work in small steps and ask you to try similar problems. It will not simply complete graded homework for you.
- **Chat with your documents.** PDFs, Word files, slides and more are parsed with [Docling](https://github.com/docling-project/docling), split into chunks, embedded, and searched semantically. The model cites headings and page numbers.
- **Separate sessions.** Each session keeps its own chat history and its own set of attached documents, so "Calculus" and "Organic Chemistry" don't mix.
- **Works with any OpenAI-compatible API.** Use OpenAI, or point it at a local or third-party server.
- **Everything stays local.** Documents, embeddings and chat history are stored on your machine in a [DuckDB](https://duckdb.org/) database and JSON files.

## Documentation

Full guides live in the [`docs/`](docs/README.md) folder.

| Guide | What's in it |
| --- | --- |
| [Getting started](docs/getting-started.md) | Install, configure, and your first tutoring chat |
| [Configuration](docs/configuration.md) | Environment variables and how to set them |
| [Model providers](docs/model-providers.md) | OpenAI, Ollama and other OpenAI-compatible servers |
| [CLI reference](docs/cli-reference.md) | Every command, option and in-chat `/` command |
| [Documents](docs/documents.md) | Adding material, supported formats, how search works |
| [Sessions](docs/sessions.md) | Sessions, history and attached documents |
| [Customizing the tutor](docs/customizing-the-tutor.md) | Change the tutoring prompt and behavior |
| [Data and privacy](docs/data-and-privacy.md) | What is stored, what is sent to your API, backups |
| [Troubleshooting](docs/troubleshooting.md) | Common errors and fixes |
| [Architecture](docs/architecture.md) | How Tutorly works inside |
| [Development](docs/development.md) | Dev setup, known gaps, contributing |

## Requirements

- Python 3.13 or newer
- [uv](https://docs.astral.sh/uv/)
- An OpenAI-compatible API that provides:
  - a **chat model with tool/function calling** support
  - an **embeddings model**
- Internet access on first use (see [First run](#first-run) and [Getting started](docs/getting-started.md))

## Installation

```bash
git clone https://github.com/NeuralSurvivor/tutorly
cd tutorly
uv tool install .
```

Or run it from the project folder without installing:

```bash
uv sync
uv run tutorly --help
```

## Configuration

Tutorly is configured with environment variables. More detail, including a `.env` workflow, is in [Configuration](docs/configuration.md); provider setup is in [Model providers](docs/model-providers.md).

| Variable | Required | Description |
| --- | --- | --- |
| `TUTORLY_API_KEY` | Yes | API key. `OPENAI_API_KEY` also works. For a local server that needs no key, set this to any value. |
| `TUTORLY_MODEL` | For chatting | Chat model name, e.g. `gpt-4o-mini`. Must support tool calling. |
| `TUTORLY_EMBEDDING_MODEL` | For documents and chatting | Embedding model name, e.g. `text-embedding-3-small`. |
| `TUTORLY_BASE_URL` | No | API base URL. Leave unset to use OpenAI. |

OpenAI:

```bash
export TUTORLY_API_KEY="sk-..."
export TUTORLY_MODEL="gpt-4o-mini"
export TUTORLY_EMBEDDING_MODEL="text-embedding-3-small"
```

A local OpenAI-compatible server (Ollama shown as an example):

```bash
export TUTORLY_BASE_URL="http://localhost:11434/v1"
export TUTORLY_API_KEY="local"
export TUTORLY_MODEL="llama3.1"
export TUTORLY_EMBEDDING_MODEL="nomic-embed-text"
```

## Quick start

```bash
# 1. Add a document to your library (path, then a name you choose)
tutorly document add ./lecture-notes.pdf calculus-notes

# 2. Create a session
tutorly session create calculus

# 3. Start chatting
tutorly session run calculus
```

Inside the chat, attach the document to the session so the tutor can search it:

```
You: /document add calculus-notes
document added to session
You: Can you help me understand the chain rule?
Assistant: Sure! Before we dive in, have you seen the derivative of a composite function like sin(x²)? ...
```

## Commands

The full reference is in [CLI reference](docs/cli-reference.md).

### Command line

| Command | What it does |
| --- | --- |
| `tutorly session create <name>` | Create a new session |
| `tutorly session run <name>` | Open a session and start chatting |
| `tutorly session delete <name>` | Delete a session and its chat history |
| `tutorly document add <path> <name> [--replace]` | Parse, chunk and embed a file under the given name. Use `--replace` to overwrite an existing document with the same name |
| `tutorly document list` | List all documents in your library |
| `tutorly document rename <old> <new>` | Rename a document |
| `tutorly document remove <name>` | Remove a document and its embeddings |

### Inside a chat session

| Command | What it does |
| --- | --- |
| `/document add <name>` | Attach a document from your library to this session |
| `/document remove <name>` | Detach a document from this session (it stays in your library) |
| `/document list` | Show the documents attached to this session |
| `/q` | Quit |

Your library is shared across sessions, but the tutor only searches the documents attached to the session you're in.

## How it works

Deeper explanations: [Documents](docs/documents.md) and [Architecture](docs/architecture.md).

1. **Ingest.** `document add` converts the file with Docling and splits it into structure-aware chunks (keeping headings and page numbers).
2. **Embed.** Each chunk is turned into a vector by your embedding model and stored in DuckDB.
3. **Retrieve.** While you chat, the model can call a `search_documents` tool. Your question is embedded and compared against the chunks of the attached documents by cosine similarity.
4. **Teach.** The best passages go back to the model, which explains them following the tutoring prompt in `src/tutorly/constants.py`. Edit that prompt to change the tutor's style.

## Where data is stored

See [Data and privacy](docs/data-and-privacy.md) for details, backups and what is sent to your API provider.

Tutorly keeps its data in your user data directory (from [platformdirs](https://github.com/tox-dev/platformdirs), app name `tutorly`):

- `db.duck`: documents, chunks and embeddings
- `sessions/<name>/session.json`: the chat history and attached documents for each session

On Linux this is `~/.local/share/tutorly/`, and on macOS `~/Library/Application Support/tutorly/`.

## First run

- DuckDB downloads its `vss` extension the first time Tutorly starts, so you need an internet connection once.
- Docling may download its parsing models the first time you add a document, which can take a while.

## Notes and limitations

More in [Troubleshooting](docs/troubleshooting.md) and [Development](docs/development.md#known-gaps-and-ideas).

- If you change `TUTORLY_EMBEDDING_MODEL`, Tutorly detects it and rebuilds all embeddings with the new model on the next run. This calls your embedding API once per chunk batch, so it can take time on a large library.
- Renaming a document does not update sessions that used the old name. The old name is dropped from those sessions the next time you open them, so re-attach it with `/document add <new-name>`.
- The tutor needs a model that supports tool calling. If a model doesn't, document search won't work.

## Development

```bash
uv sync
uv run tutorly --help
```

The source is in `src/tutorly/`:

| File | Purpose |
| --- | --- |
| `cli.py` | Command-line interface |
| `chatbot.py` | Chat loop, in-chat commands and the document search tool |
| `session_manager.py` | Sessions, chat history and attached documents |
| `document_manager.py` | Parsing, chunking, embedding and search |
| `db.py` | DuckDB connection and schema |
| `constants.py` | App name and the tutoring system prompt |
| `env.py` | Environment variable checks |
