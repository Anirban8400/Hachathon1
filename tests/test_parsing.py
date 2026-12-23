"""Check the parser against the answer key in data_v2/eval.

Run: python -m pytest
"""
import csv
import json
import re
from pathlib import Path

import pymupdf
import pytest

from docqa.ingest import ingest_folder
from docqa.loader import parse_file
from docqa.parsers import parse_html, parse_markdown, parse_pdf, parse_text
from docqa.store import DocumentStore

DATA = Path(__file__).parent.parent / "data_v2"
FILES = sorted((DATA / "raw").iterdir())


@pytest.fixture(scope="session")
def documents():
    """All parsed documents by file name. Parsed once for all tests."""
    return {path.name: parse_file(path) for path in FILES}


def normal(text):
    """Remove Markdown signs and extra spaces, as described in the dataset README."""
    return re.sub(r"\s+", " ", text.replace("`", "").replace("**", "")).strip()


# --- Checks on the real documents ---------------------------------------------

def test_metadata_matches_answer_key(documents):
    with open(DATA / "eval/documents.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == len(documents) == 17
    for row in rows:
        document = documents[row["file"]]
        found = (document.title, document.version, document.date, document.environment)
        assert found == (row["title"], row["version"], row["date"], row["environment"]), row["file"]


def test_every_quote_is_in_the_right_place(documents):
    lines = (DATA / "eval/questions.jsonl").read_text(encoding="utf-8").splitlines()
    quotes = [quote for line in lines for quote in json.loads(line)["evidence"]]
    assert quotes
    for quote in quotes:
        sections = [s for s in documents[quote["doc"]].sections if s.path == quote["section"]]
        found = any(normal(quote["quote"]) in normal(text) and block.page == quote["page"]
                    for section in sections for block in section.blocks
                    for text in (block.text, block.original))
        assert found, quote


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.name)
def test_no_text_is_lost(documents, path):
    """Every format must give the same headings and text as the Markdown source."""
    def content(sections):
        result = {}
        for section in sections:
            text = " ".join(block.text for block in section.blocks)
            result[section.path] = normal(re.sub(r"(^|\s)(•|-) ", " ", text))
        return result

    title, sections = parse_markdown((DATA / "source" / f"{path.stem}.md").read_bytes())
    document = documents[path.name]
    assert document.title == title
    assert content(document.sections) == content(sections)


def test_menus_and_page_footers_are_removed(documents):
    unwanted = ["cookies to improve", "Was this page helpful", "Privacy | Terms", "fictional product", "NimbusDesk Documentation"]
    for document in documents.values():
        text = " ".join(block.text for section in document.sections for block in section.blocks)
        assert not [words for words in unwanted if words in text], document.file_name


def test_table_that_continues_on_the_next_page():
    document = parse_file(DATA / "raw/account_access_guide_v2.pdf")
    section = next(s for s in document.sections if s.path == "Roles and permissions > Built-in roles")
    tables = [block for block in section.blocks if block.type == "table"]
    rows = [row for table in tables for row in table.text.splitlines()]
    assert [table.page for table in tables] == [2, 3]
    assert len(rows) == 7
    assert rows[-1] == "Permission: Delete the workspace | Owner: Yes | Admin: No | Member: No"


# --- Special cases for each format --------------------------------------------

def test_markdown_code_is_not_a_heading():
    _, sections = parse_markdown(b"# Title\n\n## Setup\n\n```\n# only a comment\n```\n")
    assert [(s.path, s.blocks[0].type) for s in sections] == [("Setup", "code")]


def test_html_link_and_loose_text():
    title, sections = parse_html(b"<h1>Help</h1><div>Loose text<h2 id='refund'>Refund</h2><ul><li>One</li><li>Two</li></ul></div>")
    assert title == "Help"
    assert sections[0].blocks[0].text == "Loose text"
    assert (sections[1].anchor, sections[1].blocks[0].text) == ("refund", "- One\n- Two")


def test_txt_without_underlines():
    title, sections = parse_text(b"User manual\n\nFIRST STEPS\n\nOpen the app\nand sign in.\n")
    assert (title, sections[0].path, sections[0].blocks[0].text) == ("User manual", "FIRST STEPS", "Open the app and sign in.")


def test_pdf_without_bookmarks():
    pdf = pymupdf.open(DATA / "raw/billing_policy_2026.pdf")
    pdf.set_toc([])
    title, sections = parse_pdf(pdf.tobytes())
    assert title == "NimbusDesk Billing Policy"
    assert "Refunds > Refund window" in [s.path for s in sections]


def test_pdf_with_a_banner_above_the_title(tmp_path):
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((40, 40), "SUPPORT LIBRARY", fontsize=13)
    page.insert_text((40, 90), "Access Guide", fontsize=16)
    page.insert_text((40, 130), "Version: 2.0 | Effective date: 2026-03-01", fontsize=10)
    page.insert_text((40, 170), "Lockout", fontsize=13)
    page.insert_text((40, 200), "An account is locked after three failed attempts.", fontsize=10)
    pdf.save(tmp_path / "guide.pdf")

    document = parse_file(tmp_path / "guide.pdf")
    assert (document.title, document.version, document.date) == ("Access Guide", "2.0", "2026-03-01")
    assert [s.path for s in document.sections] == ["Introduction", "Lockout"]


# --- Bad files and storage ----------------------------------------------------

def test_bad_files_do_not_stop_the_others(tmp_path):
    folder = tmp_path / "docs"
    folder.mkdir()
    scan = pymupdf.open()
    scan.new_page()
    (folder / "scan.pdf").write_bytes(scan.tobytes())
    (folder / "broken.pdf").write_bytes(b"this is not a PDF")
    (folder / "empty.txt").write_text("")
    (folder / "photo.png").write_bytes(b"123")
    (folder / "good.md").write_text("# Good\n\nSome text.")

    messages = dict(ingest_folder(folder, DocumentStore(tmp_path / "storage")))
    assert "no text found" in messages["scan.pdf"]
    assert messages["broken.pdf"].startswith("ERROR")
    assert "empty" in messages["empty.txt"]
    assert "unsupported format" in messages["photo.png"]
    assert messages["good.md"] == "parsed, 1 sections"


def test_store_follows_the_folder(tmp_path):
    folder, store = tmp_path / "docs", DocumentStore(tmp_path / "storage")
    folder.mkdir()
    file = folder / "note.md"

    file.write_text("# Note\n\nFirst text.")
    ingest_folder(folder, store)
    assert store.load_all() == [parse_file(file)]  # saved and loaded without changes
    assert ingest_folder(folder, store) == [("note.md", "unchanged")]

    file.write_text("# Note\n\nSecond text.")
    ingest_folder(folder, store)
    assert store.load("note.md").sections[0].blocks[0].text == "Second text."

    file.unlink()
    assert ingest_folder(folder, store) == [("note.md", "removed")]
    assert store.load_all() == []
