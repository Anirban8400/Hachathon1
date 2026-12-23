"""Check the reranking and the answers, with fake services. No internet needed.

Run: python -m pytest tests/test_answering.py
"""
import json
from types import SimpleNamespace

import pytest
from pinecone.errors import PineconeError

from docqa import config
from docqa.answerer import Answerer, check_answer
from docqa.chunker import chunk_document
from docqa.models import Block, Document, Section
from docqa.retriever import Retriever


def make_chunk(text, heading="Limits", page=None):
    section = Section(heading, blocks=[Block("paragraph", text, page=page)])
    return chunk_document(Document("guide.pdf", "pdf", "Guide", "1.0", "unknown", "unknown", "", [section]))[0]


# --- Finding passages ------------------------------------------------------------

class FakeIndex:
    def __init__(self, by_meaning, by_keyword=()):
        self.by_meaning, self.by_keyword = by_meaning, list(by_keyword)

    def search_meaning(self, question, limit):
        return self.by_meaning[:limit]

    def search_keywords(self, question, limit):
        return self.by_keyword[:limit]


def fake_reranker(error=None):
    """Puts the passages in reverse order, or fails."""
    def rerank(documents, **_):
        if error:
            raise error
        return SimpleNamespace(data=[SimpleNamespace(index=i) for i in reversed(range(len(documents)))])
    return SimpleNamespace(inference=SimpleNamespace(rerank=rerank))


CHUNKS = [make_chunk(f"text {i}", heading=f"Part {i}") for i in range(30)]


def test_best_passages_after_reranking():
    found = Retriever(FakeIndex(CHUNKS), fake_reranker()).find("How big?")
    assert len(found) == config.TOP_K
    assert found[0] == CHUNKS[config.CANDIDATES - 1]  # the last candidate is now first


def test_search_order_is_kept_if_the_reranker_fails():
    retriever = Retriever(FakeIndex(CHUNKS), fake_reranker(PineconeError("limit reached")))
    assert retriever.find("How big?") == CHUNKS[:config.TOP_K]


def test_keyword_search_is_added_for_codes_only():
    retriever = Retriever(FakeIndex(CHUNKS[:3], by_keyword=[CHUNKS[2], CHUNKS[9]]), fake_reranker())
    assert len(retriever.find("What does nd-403 mean?")) == 4  # one was already there
    assert len(retriever.find("What does it mean?")) == 3


def test_nothing_found():
    assert Retriever(FakeIndex([]), fake_reranker()).find("How big?") == []


# --- Checking the reply of the language model --------------------------------------

PASSAGES = [make_chunk("Uploads can be up to **25 MB** per file.", page=3), make_chunk("Uploads can be up to 50 MB.")]


def reply(status="answered", *claims, message=""):
    claims = [{"text": "claim", "sources": [{"passage": number, "quote": quote}]} for number, quote in claims]
    return {"status": status, "claims": claims, "message": message, "confidence": "high"}


def test_citation_is_complete():
    answer = check_answer(reply("answered", (1, "up to 25 MB per file")), PASSAGES)
    citation = answer.claims[0].citations[0]
    assert (citation.file_name, citation.section, citation.page) == ("guide.pdf", "Limits", 3)
    assert citation.link == "guide.pdf#page=3"
    assert answer.confidence == "high"


def test_claim_with_an_invented_quote_is_removed():
    answer = check_answer(reply("answered", (1, "up to 25 MB"), (1, "up to 99 MB")), PASSAGES)
    assert len(answer.claims) == 1
    assert answer.confidence == "low"


def test_quote_from_another_or_missing_passage_does_not_count():
    for number in (2, 0, 7):
        assert check_answer(reply("answered", (number, "25 MB per file")), PASSAGES).status == "not_found"


def test_quote_from_numbered_steps_is_accepted():
    steps = [make_chunk("1. Open Settings.\n2. Select Export.")]
    assert check_answer(reply("answered", (1, "Open Settings. Select Export.")), steps).status == "answered"


def test_year_at_the_start_of_a_line_is_not_a_list_number():
    passage = [make_chunk("Old keys stop working on 31 December\n2026. Create a new one.")]
    assert check_answer(reply("answered", (1, "31 December 2026")), passage).status == "answered"


def test_empty_quote_does_not_count():
    assert check_answer(reply("answered", (1, " ... ")), PASSAGES).status == "not_found"


def test_conflict_keeps_both_sides():
    answer = check_answer(reply("conflict", (1, "25 MB"), (2, "50 MB"), message="They differ."), PASSAGES)
    assert (answer.status, len(answer.claims), answer.message) == ("conflict", 2, "They differ.")


def fake_answerer(*contents):
    """An Answerer whose language model gives these replies, one after the other."""
    requests, contents = [], list(contents)

    def create(**request):
        requests.append(request)
        content = contents.pop(0)
        pieces = [content[i:i + 7] for i in range(0, len(content), 7)]
        return [SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=piece))]) for piece in pieces]

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return Answerer(SimpleNamespace(find=lambda question: PASSAGES), client), requests


def test_model_gets_all_passages_and_the_question():
    answerer, requests = fake_answerer(json.dumps(reply("not_found", message="Nothing about this.")))
    answer = answerer.answer("How big?")
    text = requests[0]["messages"][1]["content"]
    assert "[Passage 1]" in text and "[Passage 2]" in text and text.endswith("Question: How big?")
    assert (answer.status, answer.message) == ("not_found", "Nothing about this.")


def test_answer_grows_and_is_checked_at_the_end():
    answerer, _ = fake_answerer(json.dumps(reply("answered", (1, "25 MB per file"), (1, "99 MB"))))
    *drafts, final = answerer.stream("How big?")
    texts = ["".join(claim.text for claim in draft.claims) for draft in drafts]
    assert texts[0] == "" and texts[-1] == "claimclaim"
    assert texts == sorted(texts, key=len)  # the text only grows
    assert not any(claim.citations for draft in drafts for claim in draft.claims)
    assert len(final.claims) == 1 and final.claims[0].citations  # the invented quote is gone


def test_broken_reply_is_asked_again():
    good = json.dumps(reply("answered", (1, "25 MB per file")))
    answerer, requests = fake_answerer("{ broken", good)
    assert answerer.answer("How big?").status == "answered"
    assert len(requests) == 2


def test_error_if_every_reply_is_broken():
    answerer, _ = fake_answerer("{", "{", "{")
    with pytest.raises(json.JSONDecodeError):
        answerer.answer("How big?")


def test_special_hyphens_become_normal():
    text = json.dumps(reply("not_found", message="Use X\u2011Header"), ensure_ascii=False)
    answerer, _ = fake_answerer(text)
    assert answerer.answer("How big?").message == "Use X-Header"
