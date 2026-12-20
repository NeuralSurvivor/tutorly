# Customizing the tutor

How the tutor behaves is defined by a **system prompt** in the source file `src/tutorly/constants.py` (the `SYSTEM_PROMPT` variable). It is sent as the first message of every request. It is not stored in session files, so changes apply to all sessions, including old ones.

## What the default prompt does

| Section | Effect |
| --- | --- |
| How you teach | Find the student's level first, guide with hints before telling, use plain language and examples, work in small steps, check understanding, treat mistakes as useful information |
| Homework and assessments | Help the student work through graded assignments rather than completing them; once they have made a real attempt, confirm or correct their answer |
| Tone | Warm, short replies, one question at a time, acknowledge frustration, match the student's level |
| Accuracy | Be correct, admit uncertainty and mistakes, format only when it helps |
| Boundaries | Stay on learning, respond with care to distress, don't claim abilities it lacks (such as remembering past sessions) |
| Session flow | Greet and ask what to work on, summarize at the end of a topic and suggest next steps |

The prompt does not mention documents or the search tool. The model learns about `search_documents` from the tool description in `chatbot.py`.

## Changing it

1. Edit the text in `SYSTEM_PROMPT` in `src/tutorly/constants.py`.
2. Reinstall so the installed command picks up the change: `uv tool install --reinstall .` (not needed if you run with `uv run` from the project folder).
3. Start or reopen a session.

### Ideas

- **Stricter Socratic mode:** tell the tutor never to give a full solution, only hints and questions.
- **Faster answers:** loosen "guide before telling" so it explains directly more often.
- **Subject focus:** add a line such as "You are tutoring undergraduate physics" to set level and vocabulary.
- **Language:** tell it to reply in a specific language.
- **Encourage use of your material:** add "When the student asks about their course material, search the attached documents before answering and mention the page or heading."

Keep changes clear and short. Long, contradictory prompts make models less consistent.

## Changing the search tool

The tool definition (`TOOLS` in `src/tutorly/chatbot.py`) controls what the model is told about searching, including the `top_k` description and default of 5. To return more passages by default, change the default in `_search_documents` and in the tool description together.

## Other behavior you might want to change

| What | Where |
| --- | --- |
| Chat model, embedding model, API | Environment variables, see [Configuration](configuration.md) |
| Chunk size and chunking behavior | `HybridChunker()` in `document_manager.py` (Docling options) |
| Embedding batch size | `batch_size` in `DocumentManager.__init__` (default 64) |

See [Development](development.md) for how to work on the code.
