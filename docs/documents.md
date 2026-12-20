# Documents

Documents are the study material the tutor can search: lecture notes, textbook chapters, slides, papers. This page explains how they are stored and searched, and how to get good results.

## Library vs. session

- Your **library** holds every document you have added. It is shared by all sessions.
- Each **session** has its own list of **attached** documents. The tutor only searches the documents attached to the session you are in.

So adding a document to the library does nothing for a chat until you attach it with `/document add <name>` inside that session. Removing a document from a session (`/document remove`) leaves it in the library.

## Adding a document

```bash
tutorly document add ./path/to/file.pdf my-name
```

- `<path>` is a **local file**. URLs are not supported.
- `<name>` is the name you choose. Leading and trailing spaces are removed, and it can't be empty. Use short, meaningful names such as `calculus-ch3`, since you'll type them in chat.
- If `<name>` already exists you'll get an error unless you pass `--replace`.

What happens, step by step:

1. **Convert.** [Docling](https://github.com/docling-project/docling) reads the file and builds a structured document (headings, paragraphs, tables, page numbers).
2. **Chunk.** Docling's hybrid chunker splits the structure into passages sized for embedding. Each chunk keeps its headings and page numbers, and the heading trail is prepended to the chunk text, which helps search.
3. **Store.** Chunks are saved in the database in a single transaction.
4. **Embed.** Chunk text is sent to your embedding model in batches of 64 and the vectors are saved.

Large files take a while because of steps 1 and 4.

### Supported formats

Whatever Docling can convert. That commonly includes PDF, Word (`.docx`), PowerPoint (`.pptx`), Excel (`.xlsx`), HTML, Markdown, AsciiDoc, CSV and images. Docling can also run OCR on scanned pages. Tutorly uses Docling's default settings. The exact list depends on the Docling version, so check the Docling documentation for the current one.

If a file yields no text, you will see `No Chunks created from this document`.

### Tips for good results

- **Prefer text-based files** (digital PDFs, Word, Markdown) over scans when you can.
- **Split huge books** into chapters. Separate documents are easier to attach selectively and re-add if something changes.
- **Attach only what is relevant** to a session, so search isn't distracted by unrelated material.
- **Keep your original files.** Tutorly stores extracted text, not the file itself.

## Replacing a document

```bash
tutorly document add ./new-version.pdf my-name --replace
```

> **Caution:** with `--replace`, the old version is removed *before* the new file is parsed. If parsing fails (for example a corrupt file), the old version is already gone. Keep your original file so you can re-add it.

Sessions that had the document attached keep working, since the name is unchanged.

## Renaming a document

```bash
tutorly document rename old-name new-name
```

- Fails with an error if `new-name` already exists.
- Does not check that `old-name` exists: it reports success either way.
- Sessions still point at the old name. The next time you open such a session, the old name is silently dropped from it. Re-attach with `/document add new-name`.

## Removing a document

```bash
tutorly document remove my-name
```

Deletes the document's chunks and embeddings from the library. It reports success even if the name did not exist. Sessions that had it attached drop it the next time they are opened.

## How search works

When the tutor needs information from your material, the model calls the `search_documents` tool with a query (and optionally `top_k`, default 5).

1. The query is embedded with the same model as your documents.
2. Tutorly compares it with the chunks of the **attached** documents using cosine similarity (score = 1 − cosine distance, so higher is closer).
3. The top matches are returned to the model as JSON, each with the passage `text`, its `headings`, `page_nos`, source `document` and similarity `score`.
4. The model reads them and teaches from them.

Search is an exact scan over the relevant vectors, not an approximate index. That's fast enough for personal libraries.

The model decides when to search. If you ask something unrelated to your material, it may answer without searching. If a session has no attached documents, the tool returns `No documents are attached to this session.`

## Changing the embedding model

Vectors from different models can't be compared, so when `TUTORLY_EMBEDDING_MODEL` changes Tutorly rebuilds all embeddings the next time it opens the library. Your chunks and text are kept, only the vectors are recomputed. This calls the embedding API for every chunk, so for a big library it takes time and may cost money.

## Privacy note

The text of every chunk is sent to your embedding provider when you add a document. Use a local provider if the material is sensitive. See [Data and privacy](data-and-privacy.md).
