# Model providers

Tutorly talks to any server that implements the **OpenAI API** (the `chat.completions` and `embeddings` endpoints). You choose the server with `TUTORLY_BASE_URL` and the models with `TUTORLY_MODEL` and `TUTORLY_EMBEDDING_MODEL`. See [Configuration](configuration.md) for how to set them.

## What the provider must offer

| Requirement | Why |
| --- | --- |
| A chat model with **tool / function calling** | The tutor finds passages by calling a `search_documents` tool. Without tool support, requests can fail or the model will never search your documents. |
| An **embeddings** endpoint and model | Documents and questions are turned into vectors for search. |
| OpenAI-style authentication | The key is sent as a normal bearer token. |

### One provider for both

Chat and embeddings share the **same** base URL and API key. You cannot currently chat with one provider and embed with another. If your chat provider has no embeddings endpoint, run a local embeddings server that speaks the OpenAI API and use that for both, or pick a provider that offers both.

## OpenAI

No base URL needed:

```bash
export TUTORLY_API_KEY="sk-..."
export TUTORLY_MODEL="gpt-4o-mini"
export TUTORLY_EMBEDDING_MODEL="text-embedding-3-small"
```

The model names above are examples. Use any chat model your account can access that supports tools, and any embeddings model it offers.

## Local models with Ollama

[Ollama](https://ollama.com) exposes an OpenAI-compatible API on port 11434.

```bash
ollama pull llama3.1          # a chat model that supports tools
ollama pull nomic-embed-text  # an embeddings model

export TUTORLY_BASE_URL="http://localhost:11434/v1"
export TUTORLY_API_KEY="local"            # any non-empty value
export TUTORLY_MODEL="llama3.1"
export TUTORLY_EMBEDDING_MODEL="nomic-embed-text"
```

Not every local model supports tool calling. If the tutor ignores your documents or the server reports that tools are unsupported, switch to a model that lists tool support.

With a local server, none of your text leaves your computer. See [Data and privacy](data-and-privacy.md).

## Other OpenAI-compatible servers

Tools such as LM Studio, vLLM, llama.cpp's server, and many hosted services provide an OpenAI-compatible endpoint. For any of them:

1. Find the server's base URL (it usually ends in `/v1`) and set `TUTORLY_BASE_URL`.
2. Set `TUTORLY_API_KEY` (any value if the server doesn't check it).
3. Use model names exactly as the server lists them.
4. Confirm that the chat model supports tools and that the server has an embeddings model.

Check the provider's own documentation for the exact URL and which models support which features.

## How to check your setup

1. Add a small document: `tutorly document add notes.md test-notes`. If this succeeds, your embeddings setup works.
2. Create and open a session, attach the document with `/document add test-notes`, and ask a question that only the document can answer.
3. If the answer reflects the document's content, chat, tools and search all work.

If something fails, see [Troubleshooting](troubleshooting.md).

## Choosing models

- **Chat model:** bigger models follow the tutoring style (hints first, small steps, one question at a time) more reliably. Small local models may be more answer-happy or less consistent.
- **Embedding model:** any works. Changing it later triggers a full re-embed of your library, so choose before adding lots of material.
- **Cost:** adding documents costs embedding calls (once per chunk). Chatting costs chat tokens, and each request re-sends the whole session history, so long sessions cost more over time. See [Sessions](sessions.md).
