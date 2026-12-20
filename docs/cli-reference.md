# CLI reference

Tutorly has two kinds of commands: **shell commands** you type in your terminal (`tutorly ...`), and **chat commands** you type at the `You:` prompt (starting with `/`).

Run `tutorly --help`, `tutorly session --help` or `tutorly document --help` for built-in help.

Names that contain spaces must be quoted in the shell: `tutorly session create "organic chem"`. For simplicity, prefer names without spaces. See [Sessions](sessions.md#naming-sessions).

## Session commands

### `tutorly session create <name>`

Creates an empty session.

| Output | Meaning |
| --- | --- |
| `session successfully created` | Done |
| `session name already exists` | A session with that name exists |

### `tutorly session run <name>`

Opens the session and starts the chat loop. Requires `TUTORLY_API_KEY`, `TUTORLY_EMBEDDING_MODEL` and `TUTORLY_MODEL`.

| Output | Meaning |
| --- | --- |
| `Session does not exist!!!` | No session with that name. Create it first |
| `You:` prompt | The chat has started |

Attached documents that no longer exist in your library are dropped from the session when it opens.

### `tutorly session delete <name>`

Deletes the session and its chat history. **There is no confirmation prompt and it cannot be undone.** Documents in your library are not affected.

| Output | Meaning |
| --- | --- |
| `session successfully deleted` | Done |
| `session does not exist` | Nothing to delete |

> There is currently no `session list` command. To see your sessions, look in the `sessions/` folder of the [data directory](data-and-privacy.md#where-data-lives).

## Document commands

All document commands need `TUTORLY_API_KEY` and `TUTORLY_EMBEDDING_MODEL`. See [Documents](documents.md) for details.

### `tutorly document add <path> <name> [--replace]`

Reads the file at `<path>`, splits it into chunks, embeds them, and stores it in your library as `<name>`.

| Option | Meaning |
| --- | --- |
| `--replace` | If `<name>` already exists, replace it with this file |

| Output | Meaning |
| --- | --- |
| `Document Added Successfully` | Done |
| `A document named '<name>' already exists` | Use another name or add `--replace` |
| `No Chunks created from this document` | The file produced no text (empty or unreadable) |

### `tutorly document list`

Prints the name of each document in your library, one per line, or `No documents found`.

### `tutorly document rename <old> <new>`

Renames a document. Prints `Document renamed successfully`. If `<new>` is already taken, the command stops with an error. Sessions that used the old name lose it, so re-attach the document with `/document add <new>`.

### `tutorly document remove <name>`

Removes the document and its embeddings. Prints `Document removed successfully`.

## Chat commands

Type these at the `You:` prompt. Anything that does not start with `/` is sent to the tutor.

| Command | What it does |
| --- | --- |
| `/document add <name>` | Attach a document from your library to this session. Prints `document added to session`, `document '<name>' does not exist`, or `document '<name>' is already in this session` |
| `/document remove <name>` | Detach it from this session (it stays in the library). Prints `document removed from session` or `document '<name>' is not in this session` |
| `/document list` | List attached documents, or `No documents in this session` |
| `/q` | Quit |

Other behavior:

- An unknown command prints `Unknown command: /...`, and a malformed `/document` command prints its usage line.
- An empty line is ignored.
- `Ctrl-C` or `Ctrl-D` at the prompt exits, like `/q`.
- Replies are printed in full when ready, prefixed with `Assistant:`.
- You speak first: Tutorly does not send an opening greeting.

## Exit behavior

Configuration problems (such as a missing environment variable) and database setup failures print a one-line message and exit with a non-zero status. Other unexpected errors, like network failures during a chat, currently show a Python traceback.
