# Sessions

A session is one ongoing tutoring conversation about a topic. It has a name, a chat history and a list of attached documents.

## Why use sessions

- Keep subjects separate ("calculus", "history-essay").
- Come back later and continue where you left off. The tutor can see the earlier conversation.
- Give each subject its own set of attached documents.

## Lifecycle

```bash
tutorly session create calculus     # make it
tutorly session run calculus        # chat (as many times as you like)
tutorly session delete calculus     # remove it for good
```

See the [CLI reference](cli-reference.md#session-commands) for the exact output of each.

## Naming sessions

Session names are used as folder names on disk, and Tutorly does not validate them. To stay safe:

- Use letters, digits, `-` and `_`. Example: `calculus-2`.
- Avoid `/`, `\`, `..` and other path characters.
- Avoid spaces if you can, since they need quoting in the shell.
- Names must be unique. Creating a duplicate prints `session name already exists`.

## What a session stores

Each session lives in `sessions/<name>/session.json` inside the [data directory](data-and-privacy.md#where-data-lives):

```json
{
  "messages": [
    {"role": "user", "content": "I don't get the chain rule"},
    {"role": "assistant", "content": "Happy to help! ..."}
  ],
  "documents": ["calculus-notes"]
}
```

- `messages` are the conversation in chat-completions format. When the model searched your documents, the assistant's tool call and the tool's result (the retrieved passages) are stored too, with roles `assistant` and `tool`.
- `documents` are the names of the attached documents.
- The **system prompt is not stored**. It is added fresh each time you run a session, so [editing the prompt](customizing-the-tutor.md) affects old sessions too.

The file is saved after every exchange, using a write-then-swap so an interruption can't leave it half-written.

You can read the file, back it up or copy it. Avoid hand-editing it while Tutorly is running.

## Attached documents

Attach and detach with `/document add <name>` and `/document remove <name>` inside the chat. Only attached documents are searched. See [Documents](documents.md#library-vs-session).

When a session opens, any attached name that no longer exists in the library (removed or renamed) is dropped from the session.

## Long sessions

Every request sends the **entire** history, including earlier retrieved passages, to the model. There is no automatic trimming or summarizing. This means:

- Long sessions use more tokens and cost more per message.
- A very long session can eventually exceed the model's context window and start failing.

If a session gets unwieldy, start a new one for the next topic (`tutorly session create`), or delete the old one.

## Deleting

`tutorly session delete <name>` removes the session's database entry and its whole folder, including the history. There is no confirmation and no undo. Your documents are untouched.

## One chat at a time

Tutorly's database allows only one running Tutorly process at a time. Don't open two terminals running Tutorly against the same data directory. See [Troubleshooting](troubleshooting.md#could-not-set-lock-on-file).
