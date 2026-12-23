"""Check the search index.

Run: python -m pytest tests/test_indexing.py

The first tests use Pinecone and Hugging Face, in a namespace of their own.
They are skipped if there are no API keys. The other tests need no internet.
"""
import os
import re
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from docqa import config
from docqa.chunker import chunk_document
from docqa.indexer import SearchIndex, make_id
from docqa.loader import parse_file
from docqa.models import Block, Document, Section

RAW = Path(__file__).parent.parent / "data_v2/raw"
HAS_KEYS = os.getenv("PINECONE_API_KEY") and os.getenv("HF_TOKEN")
needs_keys = pytest.mark.skipif(not HAS_KEYS, reason="API keys are missing in .env")


# --- Search in the real documents, with the real services -----------------------

@pytest.fixture(scope="module")
def chunks():
    return [chunk for path in sorted(RAW.iterdir()) for chunk in chunk_document(parse_file(path))]


@pytest.fixture(scope="module")
def index(chunks):
    index = SearchIndex(namespace="tests")
    index.update(chunks)
    wait_until_searchable(index, chunks)
    return index


def wait_until_searchable(index, chunks):
    """Pinecone needs a moment before new chunks show up in both kinds of search."""
    vector = index.embedder.embed_question("test")
    by_meaning = {"type": "dense_vector", "fields": ["embedding"], "values": vector}
    by_keyword = {"type": "text", "fields": ["search_text"], "query": "ND-403"}
    for _ in range(45):
        if len(index.search(by_meaning, 1000)) == len(chunks) and index.search(by_keyword, 1):
            return
        time.sleep(2)
    pytest.fail("The chunks did not become searchable")


@needs_keys
def test_every_chunk_is_stored_completely(index, chunks):
    ids = {record.id for record in index.records.list(namespace="tests")}
    assert ids == {make_id(chunk) for chunk in chunks}
    assert len(ids) == 228
    # Reading all chunks back gives exactly the chunks that we stored.
    found = index.search_meaning("test", limit=1000)
    assert sorted(found, key=lambda chunk: chunk.id) == sorted(chunks, key=lambda chunk: chunk.id)


@needs_keys
def test_every_error_code_is_found_first(index, chunks):
    sections = [chunk.section for chunk in chunks if re.search(r"ND-\d+ ", chunk.section)]
    assert len(sections) == 13
    for section in sections:
        code = re.search(r"ND-\d+", section).group()
        assert index.search_keywords(code, limit=1)[0].section == section


@needs_keys
def test_other_words_with_the_same_meaning(index):
    """These questions from the dev split share almost no words with the answer."""
    expected = {
        "Do we keep paying for people who left?": "Am I charged for deactivated users?",
        "How can I leave a comment that the client won't see?": "Internal notes",
    }
    for question, heading in expected.items():
        assert any(heading in chunk.section for chunk in index.search_meaning(question, limit=5)), question


@needs_keys
def test_both_sides_of_a_conflict_are_found(index):
    question = "How many failed logins lock my account?"
    found = index.search_meaning(question, limit=5) + index.search_keywords(question, limit=5)
    versions = {chunk.version for chunk in found if chunk.section.endswith("Account lockout")}
    assert versions == {"1.0", "2.0"}


# --- Keeping the index up to date, with fake services ---------------------------

class FakeEmbedder:
    """Returns the same vector for every text and counts the texts."""
    count = 0

    def embed_passages(self, texts):
        self.count += len(texts)
        return [[1.0] for _ in texts]


class FakeRecords:
    """Keeps the records in a dictionary instead of in Pinecone."""
    def __init__(self):
        self.saved = {}

    def list(self, namespace):
        return [SimpleNamespace(id=id) for id in self.saved]

    def upsert(self, namespace, documents):
        self.saved.update({document["_id"]: document["search_text"] for document in documents})

    def delete(self, namespace, ids):
        for id in ids:
            del self.saved[id]


@pytest.fixture
def small_index():
    return SearchIndex(embedder=FakeEmbedder(), records=FakeRecords())


def make_chunks(file_name, **sections):
    sections = [Section(heading, blocks=[Block("paragraph", text)]) for heading, text in sections.items()]
    return chunk_document(Document(file_name, "md", "Test", "1.0", "unknown", "unknown", "", sections))


def is_up_to_date(index, chunks):
    return set(index.records.saved) == {make_id(chunk) for chunk in chunks}


def test_only_changed_chunks_are_processed(small_index):
    b = make_chunks("b.md", One="other")
    old = make_chunks("a.md", One="first") + b
    assert small_index.update(old) == (2, 0)
    assert small_index.update(old) == (0, 0)  # nothing changed, nothing done

    new = make_chunks("a.md", One="changed") + b
    assert small_index.update(new) == (1, 1)
    assert small_index.embedder.count == 3
    assert is_up_to_date(small_index, new)


def test_deleted_file_disappears(small_index):
    a, b = make_chunks("a.md", One="first"), make_chunks("b.md", One="other")
    small_index.update(a + b)
    assert small_index.update(b) == (0, 1)
    assert is_up_to_date(small_index, b)


def test_interrupted_update_is_repaired(small_index, monkeypatch):
    monkeypatch.setattr(config, "BATCH_SIZE", 1)
    old, new = make_chunks("a.md", One="old"), make_chunks("a.md", One="new", Two="also new")
    small_index.update(old)

    def crash(**_):
        raise RuntimeError("no internet")

    with monkeypatch.context() as patch:
        patch.setattr(small_index.records, "delete", crash)
        with pytest.raises(RuntimeError):
            small_index.update(new)

    assert not is_up_to_date(small_index, new)
    small_index.update(new)
    assert is_up_to_date(small_index, new)


def test_changed_model_processes_everything_again(small_index, monkeypatch):
    chunks = make_chunks("a.md", One="first", Two="second")
    small_index.update(chunks)
    monkeypatch.setattr(config, "EMBEDDING_MODEL", "another/model")
    assert small_index.update(chunks) == (2, 2)
    assert is_up_to_date(small_index, chunks)


def test_missing_key_is_explained(monkeypatch):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    with pytest.raises(RuntimeError, match="HF_TOKEN is missing"):
        config.get_key("HF_TOKEN")
