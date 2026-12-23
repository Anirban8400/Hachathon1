"""Check the web page and the view of a source, with a fake answerer. No internet needed.

Run: python -m pytest tests/test_app.py
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from docqa import answerer
from docqa.answerer import Answer, Citation, Claim
from docqa.source_view import find_file, passage_html, pdf_page

ROOT = Path(__file__).parent.parent
RAW = ROOT / "data_v2/raw"
PDF = Citation("account_access_guide_v2.pdf", "Access Guide", "2.0", "Account lockout", 2,
               "account_access_guide_v2.pdf#page=2", "An account is locked after 3 consecutive failed sign-in attempts.", "")
TEXT = Citation("sso_setup.md", "SSO Setup", "unknown", "Costs", None, "sso_setup.md", "It costs $10", "It costs $10 or $20.")


@pytest.fixture
def ask(monkeypatch):
    """Return a function that asks a question on the page, with a prepared answer."""
    monkeypatch.chdir(ROOT)

    def run(*answers, question="How big?"):
        def stream(self, question):
            for answer in answers:
                if isinstance(answer, Exception):
                    raise answer
                yield answer
        monkeypatch.setattr(answerer.Answerer, "__init__", lambda self: None)
        monkeypatch.setattr(answerer.Answerer, "stream", stream)
        page = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        page.text_input[0].input(question)
        return page.button[0].click().run()
    return run


def texts(page):
    return " ".join(element.value for element in page.markdown)


def test_answer_and_sources_are_shown(ask):
    draft = Answer("conflict", "", "", [Claim("Dra", [])])
    final = Answer("conflict", "They differ.", "high", [Claim("Three times.", [PDF]), Claim("Costs $10.", [TEXT])])
    page = ask(draft, final)
    assert not page.exception
    assert "Three times." in texts(page) and "Dra" not in texts(page)
    assert "Costs \\$10." in texts(page)  # otherwise $ starts a formula
    assert page.info[0].value == "They differ."
    assert len(page.expander) == 2


def test_not_found_has_no_sources(ask):
    page = ask(Answer("not_found", "Nothing about this.", "high"))
    assert page.info[0].value == "Nothing about this."
    assert not page.expander and not page.subheader


def test_weak_evidence_is_flagged(ask):
    assert ask(Answer("answered", "", "low", [Claim("Maybe.", [TEXT])])).warning


def test_error_is_explained(ask):
    page = ask(RuntimeError("no internet"))
    assert "no internet" in page.error[0].value
    assert not page.exception


def test_empty_question_does_nothing(ask):
    page = ask(RuntimeError("must not be called"), question="   ")
    assert not page.error and not page.exception


def test_quote_is_marked_in_the_pdf_page():
    path = RAW / PDF.file_name
    marked, unmarked = pdf_page(path, 2, PDF.quote), pdf_page(path, 2, "not on this page")
    assert marked.startswith(b"\x89PNG") and marked != unmarked


def test_quote_is_marked_in_the_passage():
    assert passage_html("1. Open <Settings>.\n2. Click Save.", "Open <Settings>. Click Save") == (
        "1. <mark>Open &lt;Settings&gt;.\n2. Click Save</mark>.")
    assert passage_html("Some text", "other") == "Some text"


def test_only_files_in_the_folder_are_opened():
    assert find_file(RAW, "sso_setup.md") == RAW / "sso_setup.md"
    assert find_file(RAW, "../eval/questions.jsonl") is None
