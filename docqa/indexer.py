"""The search index: keeps all chunks in Pinecone and searches in them.

A record in Pinecone has four fields:
    _id          fingerprint of the chunk, see make_id
    search_text  Pinecone searches in this by keyword
    embedding    the meaning of search_text as a vector
    chunk        the complete chunk as JSON, so we can give it back
"""
import hashlib
import json
from dataclasses import asdict

from pinecone import Pinecone, SchemaBuilder

from . import config
from .embedder import Embedder
from .models import Chunk


class SearchIndex:
    def __init__(self, namespace=config.NAMESPACE, embedder=None, records=None):
        self.namespace = namespace
        self.embedder = embedder or Embedder()
        self.records = records or connect()  # tests pass their own

    # --- Updating -------------------------------------------------------------

    def update(self, chunks):
        """Make the index match these chunks. Returns how many were added and removed.

        A changed chunk gets a new id, so it counts as one added and one removed.
        If the program stops halfway, the next run simply does the rest.
        """
        wanted = {make_id(chunk): chunk for chunk in chunks}
        stored = {record.id for record in self.records.list(namespace=self.namespace)}
        new_ids = [id for id in wanted if id not in stored]
        old_ids = [id for id in stored if id not in wanted]

        for ids in in_batches(new_ids):
            self.add(ids, [wanted[id] for id in ids])
        for ids in in_batches(old_ids):
            self.records.delete(namespace=self.namespace, ids=ids)
        return len(new_ids), len(old_ids)

    def add(self, ids, chunks):
        vectors = self.embedder.embed_passages([chunk.search_text for chunk in chunks])
        self.records.upsert(namespace=self.namespace, documents=[
            {"_id": id, "search_text": chunk.search_text, "embedding": vector, "chunk": json.dumps(asdict(chunk))}
            for id, chunk, vector in zip(ids, chunks, vectors)
        ])

    # --- Searching ------------------------------------------------------------

    def search_meaning(self, question, limit=10):
        vector = self.embedder.embed_question(question)
        return self.search({"type": "dense_vector", "fields": ["embedding"], "values": vector}, limit)

    def search_keywords(self, question, limit=10):
        return self.search({"type": "text", "fields": ["search_text"], "query": question}, limit)

    def search(self, score_by, limit):
        """Return the best chunks, best one first."""
        result = self.records.search(
            namespace=self.namespace, score_by=[score_by], top_k=limit, include_fields=["chunk"])
        return [Chunk.from_dict(json.loads(match.chunk)) for match in result.matches]


def connect():
    """Open our index in Pinecone. The first time, it is created."""
    client = Pinecone(api_key=config.get_key("PINECONE_API_KEY"))
    if not client.indexes.exists(name=config.INDEX_NAME):
        schema = (
            SchemaBuilder()
            .add_dense_vector_field("embedding", dimension=config.EMBEDDING_SIZE, metric="cosine")
            # stemming: "files" also finds "file". stop_words: ignore words like "the".
            .add_string_field("search_text", full_text_search={"language": "en", "stemming": True, "stop_words": True})
            .build()
        )
        client.indexes.create(name=config.INDEX_NAME, schema=schema)  # waits until it is ready
    return client.index(name=config.INDEX_NAME).documents


def make_id(chunk):
    """A fingerprint of the chunk and the model. It changes when either of them changes."""
    text = config.EMBEDDING_MODEL + json.dumps(asdict(chunk))
    return hashlib.sha256(text.encode()).hexdigest()


def in_batches(items):
    return [items[i:i + config.BATCH_SIZE] for i in range(0, len(items), config.BATCH_SIZE)]
