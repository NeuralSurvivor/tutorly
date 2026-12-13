import json
import os
from contextlib import contextmanager
from pathlib import Path

from docling.chunking import HybridChunker
from docling.document_converter import DocumentConverter
from openai import OpenAI

from tutorly.db import get_conn


class DocumentManager:
    def __init__(self, batch_size: int = 64):
        self.embedding_model = os.environ.get("TUTORLY_EMBEDDING_MODEL")
        if not self.embedding_model:
            raise ValueError("TUTORLY_EMBEDDING_MODEL is not set")
        self.batch_size = batch_size
        self.conn = get_conn()
        self.doc_cvtr = DocumentConverter()
        self.chunker = HybridChunker()
        self.client = OpenAI(
            base_url=os.environ.get("TUTORLY_BASE_URL"),
            api_key=os.environ.get("TUTORLY_API_KEY"),
        )
        self.embed_dim: int = 0
        self._sync_embedding_schema()
        self._embed_missing()

    @contextmanager
    def _tx(self):
        self.conn.execute("BEGIN TRANSACTION")
        try:
            yield
        except BaseException:
            self.conn.execute("ROLLBACK")
            raise
        else:
            self.conn.execute("COMMIT")

    def _probe_dim(self):
        resp = self.client.embeddings.create(
            input="dimension probe", model=self.embedding_model
        )
        return len(resp.data[0].embedding)

    def _embeddings_table_exists(self):
        return (
            self.conn.execute(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_name = 'embeddings'"
            ).fetchone()[0]
            > 0
        )

    def _sync_embedding_schema(self):
        row = self.conn.execute("SELECT model, dim FROM embedding_meta").fetchone()

        if row and row[0] == self.embedding_model and self._embeddings_table_exists():
            self.embed_dim = row[1]
            return

        self.embed_dim = self._probe_dim()
        self._reset_embeddings(self.embed_dim)

    def _reset_embeddings(self, dim: int):
        with self._tx():
            self.conn.execute("DROP TABLE IF EXISTS embeddings")
            self.conn.execute(f"""
                CREATE TABLE embeddings (
                    chunk_id  BIGINT PRIMARY KEY,
                    embedding FLOAT[{dim}] NOT NULL
                )
            """)
            self.conn.execute("DELETE FROM embedding_meta")
            self.conn.execute(
                "INSERT INTO embedding_meta VALUES (?, ?)",
                [self.embedding_model, dim],
            )

    def rebuild_embeddings(self):
        self.embed_dim = self._probe_dim()
        self._reset_embeddings(self.embed_dim)
        self._embed_missing()

    def _embed(self, texts: list[str]):
        resp = self.client.embeddings.create(input=texts, model=self.embedding_model)
        data = sorted(resp.data, key=lambda d: d.index)
        if len(data) != len(texts):
            raise RuntimeError(
                f"Embedding API returned {len(data)} vectors for {len(texts)} inputs"
            )
        return [d.embedding for d in data]

    def _embed_missing(self):
        while True:
            rows = self.conn.execute(
                """
                SELECT c.id, c.text
                FROM chunks c
                LEFT JOIN embeddings e ON e.chunk_id = c.id
                WHERE e.chunk_id IS NULL
                ORDER BY c.id
                LIMIT ?
                """,
                [self.batch_size],
            ).fetchall()
            if not rows:
                break

            vectors = self._embed([r[1] for r in rows])
            self.conn.executemany(
                f"INSERT INTO embeddings (chunk_id, embedding) "
                f"VALUES (?, ?::FLOAT[{self.embed_dim}])",
                [(r[0], v) for r, v in zip(rows, vectors)],
            )

    @staticmethod
    def _norm(name: str):
        name = name.strip()
        if not name:
            raise ValueError("Document name cannot be empty")
        return name

    def has_document(self, name: str):
        return (
            self.conn.execute(
                "SELECT count(*) FROM chunks WHERE source = ?", [self._norm(name)]
            ).fetchone()[0]
            > 0
        )

    def list_documents(self):
        """Returns (name, chunk_count) for each stored document."""
        return self.conn.execute(
            "SELECT source, count(*) FROM chunks GROUP BY source ORDER BY source"
        ).fetchall()

    def add_document(self, path: Path, name: str, replace: bool = False):
        name = self._norm(name)

        if self.has_document(name):
            if not replace:
                raise ValueError(f"A document named '{name}' already exists")
            self.remove_document(name)

        doc = self.doc_cvtr.convert(Path(path)).document
        rows = []
        for i, chunk in enumerate(self.chunker.chunk(doc)):
            meta = chunk.meta
            rows.append(
                (
                    name,
                    i,
                    self.chunker.contextualize(chunk),
                    list(meta.headings or []),
                    sorted({p.page_no for it in meta.doc_items for p in it.prov}),
                    json.dumps(meta.export_json_dict()),
                )
            )
        if not rows:
            return 0

        with self._tx():
            self.conn.executemany(
                """
                INSERT INTO chunks (source, chunk_idx, text, headings, page_nos, meta)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                rows,
            )

        self._embed_missing()
        return len(rows)

    def rename_document(self, old: str, new: str):
        old, new = self._norm(old), self._norm(new)
        if self.has_document(new):
            raise ValueError(f"A document named '{new}' already exists")
        self.conn.execute("UPDATE chunks SET source = ? WHERE source = ?", [new, old])

    def remove_document(self, name: str):
        name = self._norm(name)
        with self._tx():
            self.conn.execute(
                """
                DELETE FROM embeddings
                WHERE chunk_id IN (SELECT id FROM chunks WHERE source = ?)
                """,
                [name],
            )
            removed = self.conn.execute(
                "DELETE FROM chunks WHERE source = ? RETURNING id", [name]
            ).fetchall()
        return len(removed)

    def search(self, query: str, top_k: int = 5, documents: list[str] | None = None):
        q_emb = self._embed([query])[0]

        sql = f"""
            SELECT c.text, c.headings, c.page_nos, c.source,
                   1 - array_cosine_distance(e.embedding, ?::FLOAT[{self.embed_dim}]) AS score
            FROM embeddings e
            JOIN chunks c ON c.id = e.chunk_id
        """
        params: list = [q_emb]
        if documents:
            sql += " WHERE list_contains(?::VARCHAR[], c.source)"
            params.append([self._norm(d) for d in documents])
        sql += " ORDER BY score DESC LIMIT ?"
        params.append(top_k)

        return [
            {
                "text": r[0],
                "headings": r[1],
                "page_nos": r[2],
                "document": r[3],
                "score": r[4],
            }
            for r in self.conn.execute(sql, params).fetchall()
        ]
