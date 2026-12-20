# Getting started

This page takes you from nothing to your first tutoring chat.

## 1. What you need

- **Python 3.13 or newer.** `uv` can install it for you if you don't have it.
- **[uv](https://docs.astral.sh/uv/)**, the Python package manager Tutorly is built with.
- **An OpenAI-compatible API** with two things:
  - a chat model that supports **tool (function) calling**
  - an **embeddings** model
  
  See [Model providers](model-providers.md) if you don't have one yet.
- **Disk space and patience for the first install.** Tutorly uses [Docling](https://github.com/docling-project/docling) to read documents, and Docling brings in large machine-learning libraries (PyTorch, Transformers, an OCR engine). Expect a big download.
- **Internet access on first use** (see [First run](#first-run)).

## 2. Install

```bash
git clone https://github.com/NeuralSurvivor/tutorly
cd tutorly
uv tool install .
```

This puts a `tutorly` command on your PATH. Check it:

```bash
tutorly --help
```

If your shell says the command isn't found, run `uv tool update-shell` and open a new terminal.

Prefer not to install? Run it from the project folder:

```bash
uv sync
uv run tutorly --help
```

To update later: `git pull`, then `uv tool install --reinstall .`

## 3. Configure

Set these environment variables (full details in [Configuration](configuration.md)):

```bash
export TUTORLY_API_KEY="your-key"
export TUTORLY_MODEL="your-chat-model"
export TUTORLY_EMBEDDING_MODEL="your-embedding-model"
# only if you are not using OpenAI:
# export TUTORLY_BASE_URL="http://localhost:11434/v1"
```

Windows PowerShell uses `$env:TUTORLY_API_KEY = "your-key"` instead of `export`.

## 4. Add a document

```bash
tutorly document add ./lecture-notes.pdf calculus-notes
```

The first argument is the file, the second is the name you will use to refer to it. Tutorly reads the file, splits it into chunks and embeds them. This can take a while for long files.

```bash
tutorly document list
```

## 5. Create a session and chat

```bash
tutorly session create calculus
tutorly session run calculus
```

You'll get a `You:` prompt. Attach your document to this session so the tutor can search it:

```
You: /document add calculus-notes
document added to session
You: I don't get the chain rule
Assistant: Happy to help! Have you worked with composite functions like sin(x^2) before?
```

Type `/q` to quit. Run `tutorly session run calculus` again any time to continue: the history and attached documents are remembered.

## First run

- On the first start, DuckDB downloads its `vss` extension. This needs internet once, and DuckDB keeps it afterwards.
- The first time you add a document, Docling may download its parsing and OCR models. This is also a one-time cost.
- The first time you use a given embedding model, Tutorly makes a tiny API call to learn the vector size.

## Next steps

- [CLI reference](cli-reference.md) for every command
- [Documents](documents.md) to get better answers from your material
- [Troubleshooting](troubleshooting.md) if something goes wrong
