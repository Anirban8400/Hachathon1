"""Answer a question from the documents, with a source for every claim.

The language model writes the claims. We then check every quote ourselves: a
claim without a real quote is removed, so the model cannot make things up unseen.
"""
import json
import re
from dataclasses import dataclass, field

from jiter import from_json
from openai import APIError, OpenAI

from . import config, prompt
from .retriever import Retriever


@dataclass
class Citation:
    file_name: str
    title: str
    version: str
    section: str
    page: int | None  # PDF only
    link: str         # "user_guide_v2.pdf#page=3"
    quote: str
    passage: str      # the whole text around the quote


@dataclass
class Claim:
    text: str
    citations: list[Citation]


@dataclass
class Answer:
    status: str      # "answered", "conflict", "needs_clarification" or "not_found"
    message: str     # explains the conflict, asks for details or says what is missing
    confidence: str  # "high" or "low"
    claims: list[Claim] = field(default_factory=list)


class Answerer:
    def __init__(self, retriever=None, client=None):
        self.retriever = retriever or Retriever()
        self.client = client or OpenAI(base_url=config.LLM_URL, api_key=config.get_key(config.LLM_KEY), timeout=60)

    def answer(self, question):
        """Return the finished answer."""
        *_, answer = self.stream(question)
        return answer

    def stream(self, question):
        """Give the answer while it is written: first drafts that grow, and at the end the checked answer.

        Drafts have no citations yet, because a quote can only be checked when it is complete.
        """
        chunks = self.retriever.find(question)
        for tries_left in (2, 1, 0):
            try:
                text = ""
                for piece in self.ask_model(question, chunks):
                    text += piece
                    yield make_draft(text)
                yield check_answer(json.loads(text), chunks)
                return
            except (APIError, ValueError):
                # Now and then the model fills in the form wrongly. Asking again helps.
                if tries_left == 0:
                    raise

    def ask_model(self, question, chunks):
        """Give the reply of the model piece by piece. Together, the pieces are a filled in ANSWER_FORM."""
        response = self.client.chat.completions.create(
            model=config.LLM_MODEL,
            temperature=0,  # as little variation as possible
            reasoning_effort=config.LLM_EFFORT,
            stream=True,
            messages=[
                {"role": "system", "content": prompt.INSTRUCTIONS},
                {"role": "user", "content": prompt.make_question(question, chunks)},
            ],
            response_format={"type": "json_schema", "json_schema": {
                "name": "answer", "strict": True, "schema": prompt.ANSWER_FORM}},
        )
        for event in response:
            if event.choices and event.choices[0].delta.content:
                # Some models write special hyphens and spaces. They break codes when you copy them.
                yield event.choices[0].delta.content.replace("\u2011", "-").replace("\u202f", " ")


def make_draft(text):
    """Turn a reply that is not finished yet into an Answer without citations."""
    data = from_json(text.encode(), partial_mode="trailing-strings") if text.strip() else {}
    claims = [Claim(claim["text"], []) for claim in data.get("claims", []) if claim.get("text")]
    return Answer(data.get("status", ""), data.get("message", ""), data.get("confidence", ""), claims)


def check_answer(data, chunks):
    """Turn the model's reply into an Answer and keep only claims with a real quote."""
    answer = Answer(data["status"], data["message"], data["confidence"])
    if answer.status in ("needs_clarification", "not_found"):
        return answer

    for claim in data["claims"]:
        citations = [make_citation(chunks[source["passage"] - 1], source["quote"])
                     for source in claim["sources"] if is_real(source, chunks)]
        if citations:
            answer.claims.append(Claim(claim["text"], citations))

    if not answer.claims:
        return Answer("not_found", "I could not find reliable evidence for an answer in the documents.", "low")
    if len(answer.claims) < len(data["claims"]):
        answer.confidence = "low"
        answer.message += " Some claims were removed because their source could not be confirmed."
    return answer


def is_real(source, chunks):
    """True if the passage exists and really contains the quote."""
    if not 1 <= source["passage"] <= len(chunks):
        return False
    quote = only_words(source["quote"])
    return bool(quote) and quote in only_words(chunks[source["passage"] - 1].search_text)


def only_words(text):
    """Ignore capitals, punctuation, line breaks and list numbers when we compare texts."""
    text = re.sub(r"^\d{1,2}\. ", "", text, flags=re.MULTILINE)
    return " ".join(re.findall(r"\w+", text.lower()))


def make_citation(chunk, quote):
    # The page of the block with the quote, because a section can continue on the next page.
    pages = [block.page for block in chunk.blocks if only_words(quote) in only_words(block.text)]
    page = pages[0] if pages else chunk.blocks[0].page

    place = f"page={page}" if page else chunk.anchor
    link = f"{chunk.file_name}#{place}" if place else chunk.file_name
    return Citation(chunk.file_name, chunk.title, chunk.version, chunk.section, page, link, quote, chunk.text)
