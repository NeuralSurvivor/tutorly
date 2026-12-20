# Architecture

How Tutorly is built, for anyone who wants to understand or change it.

## Overview

Tutorly is a small Python package (`src/tutorly/`) that exposes one console command, `tutorly`. It combines:

- **argparse** for the command-line interface
- **DuckDB** (with the `vss` extension loaded) for storage and vector math
- **Docling** for reading and chunking documents
- the **OpenAI Python SDK** for chat and embeddings, pointed at any OpenAI-compatible server
- **platformdirs** to find the right data folder on each operating system

## Modules

| Module | Responsibility |
| --- | --- |
| `__init__.py` | `main()`: set up the database, then start the CLI; turns setup errors into clean exits |
| `cli.py` | Defines the commands and routes them to the managers. Creates `DocumentManager` lazily |
| `session_manager.py` | `SessionManager`: sessions table, per-session JSON files, chat history, attached documents |
| `document_manager.py` | `DocumentManager`: convert, chunk, embed, store, rename, remove and search documents |
| `chatbot.py` | The `chatbot` class: chat loop, `/` commands, tool definition and tool execution |
| `db.py` | DuckDB connection helper and schema creation |
| `constants.py` | App name and the tutoring system prompt |
| `env.py` | `ConfigError` and checks for required environment variables |

Dependency direction: `cli` → `chatbot` → `session_manager` → `document_manager` → `db`. `env` and `constants` are used by several.

## Startup

```mermaid
flowchart TD
    A["tutorly (entry point: tutorly:main)"] --> B["db_init(): create tables if missing"]
    B -->|fails| X["print error and exit"]
    B --> C["CLI(): parse arguments"]
    C --> D{command}
    D -->|session create/delete| E["SessionManager only"]
    D -->|document ...| F["DocumentManager (checks env, syncs embeddings)"]
    D -->|session run| G["DocumentManager, then chatbot loop"]
```

`session create` and `session delete` never build a `DocumentManager`, so they need no API access. Building one checks the environment variables, makes sure the embeddings table matches the configured model (probing the API for the vector size if not) and embeds any chunks that are missing vectors.

## Database

Single file `db.duck` with four tables:

| Table | Columns | Purpose |
| --- | --- | --- |
| `sessions` | `session_id` (sequence, PK), `session_name` (unique) | Registry of sessions. The chat data itself lives in JSON files |
| `chunks` | `id` (sequence, PK), `source` (document name), `chunk_idx`, `text`, `headings` (`VARCHAR[]`), `page_nos` (`INTEGER[]`), `meta` (JSON) | One row per chunk. An index on `source` speeds lookups by document |
| `embedding_meta` | `model`, `dim` | Which model and vector size the `embeddings` table was built for |
| `embeddings` | `chunk_id` (PK), `embedding` (`FLOAT[dim]`) | One vector per chunk. Created on demand because the size depends on the model |

Notes:

- A "document" is just the set of `chunks` rows sharing a `source` value. There is no separate documents table, so renaming updates `source`, and a document exists if it has at least one chunk.
- `embeddings` is dropped and recreated when the model changes. `_embed_missing` then fills any chunk that has no vector, so it also resumes interrupted embedding runs.
- The `vss` extension is loaded and its experimental HNSW persistence flag is enabled, but no HNSW index is created. Search is an exact scan with `array_cosine_distance`.
- Each manager opens its own DuckDB connection to the same file. DuckDB allows several connections within one process, but only one process at a time.
- Multi-step writes use transactions: adding chunks, removing a document, resetting embeddings and creating a session.

## Adding a document

```mermaid
flowchart LR
    F["file"] --> C["Docling DocumentConverter"]
    C --> K["HybridChunker"]
    K --> R["chunk rows: name, index, contextualized text, headings, pages, metadata"]
    R --> T[("chunks table (one transaction)")]
    T --> M["_embed_missing: batches of 64"]
    M --> API["embeddings API"]
    API --> E[("embeddings table")]
```

The stored chunk text is the chunker's **contextualized** text, meaning the heading trail is included, and that same text is what gets embedded.

## Chat and tool calling

```mermaid
sequenceDiagram
    participant U as You
    participant B as chatbot.run
    participant L as Chat model
    participant D as DocumentManager
    U->>B: question
    B->>B: append to history and save
    loop until the model answers without tools
        B->>L: system prompt + history + tool definition
        L-->>B: reply (maybe tool calls)
        opt tool calls
            B->>D: search(query, top_k, attached documents)
            D-->>B: passages as JSON
            B->>B: save reply + tool results together
        end
    end
    B-->>U: Assistant: reply
```

Details:

- The system prompt is prepended in memory on each run and never saved.
- The only tool is `search_documents(query, top_k)`. Tool arguments are parsed from JSON, and errors are returned to the model as text (`Tool error: ...`) rather than crashing the chat.
- A reply that contains tool calls is saved together with all of its tool results in one write, so the stored history never has a tool call without an answer.
- Messages are normalized before saving and loading: only `role`, `content`, `tool_calls`, `tool_call_id` and `name` are kept, which avoids sending provider-specific or null fields back to the API.
- The model's reply is printed once complete. Nothing is streamed.

## Sessions on disk

The `sessions` table gives each session an id and enforces unique names. The conversation and the list of attached documents live in `sessions/<name>/session.json`, written via a temporary file and an atomic replace. Creating a session inserts the row and writes the file inside one transaction; deleting removes the row and the folder.

## Error handling

| Kind | Handling |
| --- | --- |
| Missing configuration | `ConfigError`, printed as one line, non-zero exit |
| Database setup failure | Printed as one line, non-zero exit |
| Duplicate session | Caught, friendly message |
| Tool failures during chat | Reported to the model as text |
| API errors, bad paths, conversion failures, rename to an existing name | Not caught: Python traceback |

## Design choices

- **DuckDB for everything structured**: one local file, real SQL, built-in vector functions, no server.
- **JSON files for chat history**: simple to read, copy and back up.
- **Lazy document manager**: keeps commands that don't need the API working without it.
- **Plain OpenAI-compatible API**: works with hosted and local providers without provider-specific code.

For known gaps and improvement ideas, see [Development](development.md).
