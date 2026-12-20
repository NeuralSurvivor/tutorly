# Configuration

Tutorly is configured entirely with environment variables. It does **not** read a `.env` file by itself (see [Using a .env file](#using-a-env-file)).

## Variables

| Variable | Needed for | Description |
| --- | --- | --- |
| `TUTORLY_API_KEY` | all `document` commands and `session run` | API key for your provider. `OPENAI_API_KEY` is accepted as a fallback. For a local server that needs no key, set any non-empty value. |
| `TUTORLY_EMBEDDING_MODEL` | all `document` commands and `session run` | Name of the embeddings model, e.g. `text-embedding-3-small`. |
| `TUTORLY_MODEL` | `session run` | Name of the chat model. It must support tool calling. |
| `TUTORLY_BASE_URL` | optional | Base URL of an OpenAI-compatible API, usually ending in `/v1`. If unset, the official OpenAI API is used. |

### What needs what

| Command | API key | Embedding model | Chat model |
| --- | :---: | :---: | :---: |
| `session create`, `session delete` | no | no | no |
| `document add / list / rename / remove` | yes | yes | no |
| `session run` | yes | yes | yes |

`session create` and `session delete` work without any configuration. Everything else checks its variables at startup and prints a message naming what is missing, for example:

```
Missing required environment variable(s): TUTORLY_API_KEY. (For a local server that needs no key, set TUTORLY_API_KEY to any value.)
```

Note that `document list`, `rename` and `remove` still need the API settings, because Tutorly checks that embeddings are in sync with your model each time it opens the document library.

## Setting variables

### macOS and Linux (bash, zsh)

For the current terminal:

```bash
export TUTORLY_API_KEY="..."
export TUTORLY_MODEL="..."
export TUTORLY_EMBEDDING_MODEL="..."
```

To make them permanent, add those lines to `~/.bashrc` or `~/.zshrc`, then open a new terminal.

### Windows PowerShell

Current window:

```powershell
$env:TUTORLY_API_KEY = "..."
$env:TUTORLY_MODEL = "..."
$env:TUTORLY_EMBEDDING_MODEL = "..."
```

Permanent (applies to new windows):

```powershell
setx TUTORLY_API_KEY "..."
setx TUTORLY_MODEL "..."
setx TUTORLY_EMBEDDING_MODEL "..."
```

### Using a .env file

Tutorly does not load `.env` files on its own. Two easy options:

```bash
# bash/zsh: load the file into your shell, then run Tutorly
set -a; source .env; set +a
tutorly session run calculus

# or, when running from the project folder with uv
uv run --env-file .env tutorly session run calculus
```

Example `.env`:

```
TUTORLY_API_KEY=your-key
TUTORLY_MODEL=your-chat-model
TUTORLY_EMBEDDING_MODEL=your-embedding-model
```

Keep this file out of version control and don't share it: it contains your API key.

## Changing models

- **Chat model:** change `TUTORLY_MODEL` any time. Existing sessions keep working.
- **Embedding model:** if you change `TUTORLY_EMBEDDING_MODEL`, Tutorly notices on the next run, discards the old vectors and re-embeds every stored chunk with the new model. This makes API calls for your whole library, so it can take a while and may cost money. Vectors from different models are not comparable, which is why a full rebuild is needed.

## Where Tutorly stores data

Not configurable through environment variables. See [Data and privacy](data-and-privacy.md).
