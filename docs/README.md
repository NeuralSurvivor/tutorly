# Tutorly documentation

Everything you need to install, use, understand and extend Tutorly.

## Start here

| If you want to... | Read |
| --- | --- |
| Install Tutorly and have your first tutoring chat | [Getting started](getting-started.md) |
| Set the API key, models and base URL | [Configuration](configuration.md) |
| Pick or set up a model provider (OpenAI, Ollama, others) | [Model providers](model-providers.md) |

## Using Tutorly

| Page | What it covers |
| --- | --- |
| [CLI reference](cli-reference.md) | Every command, option and in-chat `/` command, with the messages you will see |
| [Documents](documents.md) | Adding, replacing, renaming and removing study material; supported formats; how search works |
| [Sessions](sessions.md) | Creating, running and deleting sessions; how history and attached documents behave |
| [Customizing the tutor](customizing-the-tutor.md) | How the tutoring prompt works and how to change it |
| [Data and privacy](data-and-privacy.md) | What is stored where, what is sent to your API, backups and resetting |
| [Troubleshooting](troubleshooting.md) | Error messages and how to fix them |

## Understanding and extending Tutorly

| Page | What it covers |
| --- | --- |
| [Architecture](architecture.md) | Modules, data flow, database schema, the chat and tool-calling loop |
| [Development](development.md) | Setting up a dev environment, code layout, known gaps and ideas |

## Quick summary

Tutorly is a command-line tutor. You add study documents to a **library**, create **sessions**, attach documents to a session, and chat. The model can search the attached documents with a `search_documents` tool and teaches using hints and small steps. Documents, embeddings and chat history are stored locally; text is sent to the API you configure.

Back to the [project README](../README.md).
