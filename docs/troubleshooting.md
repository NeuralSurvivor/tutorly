# Troubleshooting

Find your message or symptom below.

## Installation and startup

### `tutorly: command not found`

Run `uv tool update-shell`, then open a new terminal. Or run it without installing: `uv run tutorly ...` from the project folder.

### Python version errors

Tutorly needs Python 3.13 or newer. `uv` can download a suitable Python automatically when you run `uv tool install .` or `uv sync`. If you've turned that off, install Python 3.13 yourself.

### The install is slow or huge

Normal. Docling depends on PyTorch, Transformers and an OCR engine. See [Getting started](getting-started.md).

### `Database initialisation failed: ... Failed to download extension "vss"`

Tutorly's database needs DuckDB's `vss` extension, which is downloaded from DuckDB's extension server the first time it runs. Connect to the internet (check any proxy or firewall) and run again. After a successful download DuckDB keeps a local copy.

### `Could not set lock on file`

The database allows only one Tutorly process at a time. Another terminal, or a Tutorly that's still running, has it open. Close it and retry. If you're sure nothing is running, a crashed process may still be holding on: check for stray `python` processes.

## Configuration

### `Missing required environment variable(s): ...`

Set the variable named in the message. See [Configuration](configuration.md) for what each command needs. If you set it in one terminal, it isn't visible in another. For permanent setup see [Setting variables](configuration.md#setting-variables).

### Variables are set but Tutorly doesn't see them

- You may have set them in a different terminal window.
- On Windows, `setx` only affects **new** windows.
- Tutorly doesn't read `.env` files by itself. See [Using a .env file](configuration.md#using-a-env-file).

## API errors

These currently appear as Python tracebacks. The last line tells you the cause.

| Message contains | Likely cause | Fix |
| --- | --- | --- |
| `401`, `Incorrect API key`, `AuthenticationError` | Wrong or missing key | Check `TUTORLY_API_KEY` |
| `404`, `model ... not found` | Wrong model name, or the model isn't available on your server | Check `TUTORLY_MODEL` / `TUTORLY_EMBEDDING_MODEL` against your provider's model list |
| `Connection error`, `APIConnectionError` | Server isn't reachable | Check your internet, that the local server is running, and that `TUTORLY_BASE_URL` is right (usually ends in `/v1`) |
| `400` mentioning tools or functions | The chat model doesn't support tool calling | Use a model that supports tools. See [Model providers](model-providers.md) |
| `429`, rate limit | Too many requests or no quota | Wait, or check your plan. When adding large documents, retry |
| `400` mentioning context length or too many tokens | The session history is too long for the model | Start a new session. See [Sessions](sessions.md#long-sessions) |

## Documents

### `No Chunks created from this document`

The file has no extractable text. It might be empty, a scan Docling couldn't read, or an unsupported type. Try another format or a text-based version.

### Adding a document is very slow

Parsing and embedding large files takes time. On first use Docling also downloads models. Splitting a big book into chapters helps.

### `A document named '<name>' already exists`

Pick a different name, or use `--replace`. See [Replacing a document](documents.md#replacing-a-document).

### A document vanished from my session

It was removed or renamed in the library. Opening a session drops attached names that don't exist. Re-attach with `/document add <name>`.

### The tutor doesn't use my document

1. Run `/document list`. Is it attached to this session?
2. Ask something specific to the document.
3. Make sure your chat model supports tool calling. Without it, searches may never happen.
4. Check the document was added correctly with `tutorly document list`.

### Answers are off-topic or poor

- Attach only relevant documents.
- Ask more specific questions that use the document's own terms.
- Prefer clean, text-based source files.
- Try a different embedding model. Changing it triggers a full rebuild, see [Documents](documents.md#changing-the-embedding-model).

### I replaced a document and lost the old one

`--replace` deletes the old copy before parsing the new file. If parsing failed, add the original again.

## Sessions

### `Session does not exist!!!`

Check the spelling. Tutorly has no `session list` command yet, so look inside the `sessions/` folder of the [data directory](data-and-privacy.md#where-data-lives) to see names.

### A session returns API errors every time

If a crash left the history in a bad state (for example, a tool call with no matching tool reply at the end), the API rejects every request. Fix:

1. Close Tutorly.
2. Open `sessions/<name>/session.json`.
3. In `messages`, remove the trailing entries back to the last complete exchange. Delete any final `assistant` message that has `tool_calls` but isn't followed by matching `tool` messages.
4. Save, and rerun.

Or start a fresh session.

### I can't create a session with a certain name

Session names become folder names. Avoid slashes and unusual characters. See [Naming sessions](sessions.md#naming-sessions).

## Still stuck?

- Re-run with `--help` for the command to check its arguments.
- Check [Data and privacy](data-and-privacy.md#resetting) for how to reset your data.
- Open an issue on the [GitHub repository](https://github.com/NeuralSurvivor/tutorly) with the exact command you ran and the last lines of the error.
