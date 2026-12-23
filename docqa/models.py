"""The common structure that every document is turned into.

A Document has Sections, and a Section has Blocks:

    Document  "NimbusDesk Billing Policy"
      Section   "Refunds > Refund window"
        Block     "Customers can request a full refund within 14 days..."
"""
from dataclasses import dataclass, field

UNKNOWN = "unknown"  # used when a document does not state its version, date, ...


@dataclass
class Block:
    """One paragraph, list, table or piece of code."""

    type: str                 # "paragraph", "list", "table" or "code"
    text: str                 # the text we search in
    page: int | None = None   # page number, PDF only
    line: int | None = None   # line number, Markdown and TXT only
    original: str = ""        # tables only: the table as rows and columns


@dataclass
class Section:
    """All blocks that belong to one heading."""

    path: str                 # headings joined together: "Refunds > Refund window"
    anchor: str = ""          # link inside an HTML page: "can-i-get-my-money-back"
    blocks: list[Block] = field(default_factory=list)


@dataclass
class Document:
    """One parsed file."""

    file_name: str
    format: str
    title: str
    version: str
    date: str
    environment: str
    file_hash: str            # changes when the content of the file changes
    sections: list[Section] = field(default_factory=list)


@dataclass
class Chunk:
    """A passage that search can find: one section, or part of a long section."""

    id: str                   # "usage_limits.md#api-limits-api-rate-limit"
    file_name: str
    title: str
    section: str              # the heading path
    version: str
    date: str
    environment: str
    anchor: str
    context_prefix: str       # title, version, date, environment and headings
    text: str                 # the passage itself; tables as "Plan: Team | Storage: 100 GB"
    search_text: str          # context_prefix + text
    blocks: list[Block]       # the same passage with page, line and original table, for citations
    parent_chunk_id: str | None = None  # the text under the heading above this one
    prev_chunk_id: str | None = None    # neighbours in the same document
    next_chunk_id: str | None = None

    @classmethod
    def from_dict(cls, data):
        """Build a chunk from saved data."""
        return cls(**{**data, "blocks": [Block(**block) for block in data["blocks"]]})
