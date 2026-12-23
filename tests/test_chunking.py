"""Check the chunks against the answer key, and the splitting of long sections.

Run: python -m pytest tests/test_chunking.py
"""
import json
import re
from pathlib import Path

import pytest

from docqa.chunker import MAX_WORDS, chunk_document, count_words
from docqa.loader import parse_file
from docqa.models import Block, Document, Section
from docqa.parsers.common import make_table
from docqa.store import DocumentStore

DATA = Path(__file__).parent.parent / "data_v2"


@pytest.fixture(scope="module")
def documents():
    return [parse_file(path) for path in sorted((DATA / "raw").iterdir())]


@pytest.fixture(scope="module")
def chunks(documents):
    return [chunk for document in documents for chunk in chunk_document(document)]


def make_document(*sections, version="unknown", date="unknown", environment="unknown"):
    return Document("test.md", "md", "Test", version, date, environment, "", list(sections))


def paragraph(text):
    return Block("paragraph", text)


def normal(text):
    return re.sub(r"\s+", " ", text.replace("`", "").replace("**", "")).strip()


# --- The real documents -------------------------------------------------------

def test_only_version_lines_are_skipped(documents, chunks):
    sections = {(d.file_name, s.path) for d in documents for s in d.sections}
    skipped = sections - {(c.file_name, c.section) for c in chunks}
    assert skipped == {(name, "Introduction") for name in
                       ("error_codes.txt", "release_notes_v2.0.txt", "release_notes_v2.1.txt")}


def test_every_quote_is_whole_in_one_chunk(chunks):
    """A question may need several chunks, but each single quote must fit in one."""
    lines = (DATA / "eval/questions.jsonl").read_text(encoding="utf-8").splitlines()
    for quote in [quote for line in lines for quote in json.loads(line)["evidence"]]:
        found = [chunk for chunk in chunks if chunk.file_name == quote["doc"]
                 and any(normal(quote["quote"]) in normal(text) and block.page == quote["page"]
                         for block in chunk.blocks for text in (block.text, block.original))]
        assert [chunk.section for chunk in found] == [quote["section"]], quote


def test_ids_and_links(documents, chunks):
    ids = [chunk.id for chunk in chunks]
    assert len(set(ids)) == len(ids)
    assert ids == [chunk.id for document in documents for chunk in chunk_document(document)]  # same every time

    by_id = {chunk.id: chunk for chunk in chunks}
    for chunk in chunks:
        if chunk.next_chunk_id:
            assert by_id[chunk.next_chunk_id].prev_chunk_id == chunk.id
            assert by_id[chunk.next_chunk_id].file_name == chunk.file_name
        assert chunk.parent_chunk_id is None or chunk.parent_chunk_id in by_id


def test_save_and_load(chunks, tmp_path):
    store = DocumentStore(tmp_path)
    store.save_chunks(chunks)
    assert store.load_chunks() == chunks


# --- Context, ids and parents -------------------------------------------------

def test_prefix_leaves_out_unknown_values():
    section = Section("Limits", blocks=[paragraph("Text.")])
    known = chunk_document(make_document(section, version="2.0", date="2026-03-01", environment="staging"))[0]
    unknown = chunk_document(make_document(section))[0]
    assert known.context_prefix == "Test (version 2.0, 2026-03-01, staging) > Limits"
    assert unknown.search_text == "Test > Limits\nText."


def test_repeated_headings_get_different_ids():
    sections = [Section(path, blocks=[paragraph("Text.")]) for path in ("Notes", "Notes", "Notes 2")]
    ids = [chunk.id for chunk in chunk_document(make_document(*sections))]
    assert ids == ["test.md#notes", "test.md#notes-2", "test.md#notes-2-2"]


def test_parent_is_the_nearest_heading_with_text():
    paths = ["Introduction", "Plans", "Plans > Team", "Plans > Team > Price", "Other > Topic"]
    chunks = chunk_document(make_document(*[Section(path, blocks=[paragraph("Text.")]) for path in paths]))
    parents = {chunk.section: chunk.parent_chunk_id for chunk in chunks}
    assert parents == {
        "Introduction": None,
        "Plans": "test.md#introduction",
        "Plans > Team": "test.md#plans",
        "Plans > Team > Price": "test.md#plans-team",
        "Other > Topic": "test.md#introduction",
    }


# --- Long sections ------------------------------------------------------------

def test_long_section_is_split_between_paragraphs():
    blocks = [Block("paragraph", f"start{n} " + "word " * 98 + f"end{n}", page=n) for n in range(1, 6)]
    chunks = chunk_document(make_document(Section("Long", blocks=blocks)))
    assert [chunk.id for chunk in chunks] == [f"test.md#long#part-{n}" for n in (1, 2, 3)]
    assert [[block.page for block in chunk.blocks] for chunk in chunks] == [[1, 2], [3, 4], [5]]
    assert [block for chunk in chunks for block in chunk.blocks] == blocks  # nothing lost or repeated


def test_long_table_is_split_between_rows():
    rows = [["Plan", "Note"]] + [[f"P{n}", "word " * 48] for n in range(12)]
    table = make_table(rows, page=7)
    chunks = chunk_document(make_document(Section("Table", blocks=[table])))
    parts = [block for chunk in chunks for block in chunk.blocks]

    assert len(chunks) == 3
    assert "\n".join(part.text for part in parts) == table.text
    for part in parts:
        header, *original_rows = part.original.split("\n")
        assert (header, part.page) == ("| Plan | Note |", 7)
        plans = re.findall(r"P\d+", part.text)
        assert plans == re.findall(r"P\d+", "".join(original_rows))  # both versions hold the same rows


def test_long_paragraph_overlaps_by_one_sentence():
    sentences = [f"Sentence {n} has exactly ten words in it for testing." for n in range(60)]
    chunks = chunk_document(make_document(Section("Text", blocks=[paragraph(" ".join(sentences))])))
    parts = [re.split(r"(?<=\.) ", chunk.text) for chunk in chunks]

    assert all(count_words(chunk.text) <= MAX_WORDS for chunk in chunks)
    for left, right in zip(parts, parts[1:]):
        assert left[-1] == right[0]
    assert parts[0] + [s for part in parts[1:] for s in part[1:]] == sentences  # nothing lost
