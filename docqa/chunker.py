"""Split a document into chunks: the passages that search will find.

Rules:
- One section becomes one chunk. Sections are never merged.
- A section above MAX_WORDS is split between blocks. A single block that is too
  long is split between table rows, list items or sentences.
- Only sentences overlap, by one, so that a chunk does not start with an "It"
  that refers to a sentence we cut off.
"""
import re
from dataclasses import replace

from .metadata import is_only_metadata
from .models import UNKNOWN, Chunk

MAX_WORDS = 250


def chunk_document(document):
    """Return all chunks of one document, linked to each other."""
    chunks = []
    used_slugs = set()
    first_chunks = {}  # heading path -> id of its first chunk, to find parents

    for section in document.sections:
        if section.path == "Introduction" and is_only_metadata(" ".join(b.text for b in section.blocks)):
            continue  # only the version line, which every chunk already has

        section_id = f"{document.file_name}#{make_slug(section.path, used_slugs)}"
        parent_id = find_parent(section.path, first_chunks)
        prefix = make_prefix(document, section)
        parts = split_section(section.blocks)

        for number, blocks in enumerate(parts, start=1):
            text = "\n".join(block.text for block in blocks)
            chunks.append(Chunk(
                id=section_id if len(parts) == 1 else f"{section_id}#part-{number}",
                file_name=document.file_name,
                title=document.title,
                section=section.path,
                version=document.version,
                date=document.date,
                environment=document.environment,
                anchor=section.anchor,
                context_prefix=prefix,
                text=text,
                search_text=f"{prefix}\n{text}",
                blocks=blocks,
                parent_chunk_id=parent_id,
            ))
        first_chunks[section.path] = chunks[-len(parts)].id

    for left, right in zip(chunks, chunks[1:]):
        left.next_chunk_id = right.id
        right.prev_chunk_id = left.id
    return chunks


# --- Context and ids ----------------------------------------------------------

def make_prefix(document, section):
    """Say where a chunk comes from. Unknown values are left out.

    NimbusDesk Usage Limits (version 2.0, 2026-03-01, production) > API limits > API rate limit
    """
    version = f"version {document.version}" if document.version != UNKNOWN else UNKNOWN
    known = [value for value in (version, document.date, document.environment) if value != UNKNOWN]
    details = f" ({', '.join(known)})" if known else ""
    return f"{document.title}{details} > {section.path}"


def make_slug(path, used_slugs):
    """Turn a heading path into an id. A repeated heading gets -2, -3, ..."""
    slug = base = re.sub(r"\W+", "-", path.lower()).strip("-") or "section"
    number = 2
    while slug in used_slugs:
        slug = f"{base}-{number}"
        number += 1
    used_slugs.add(slug)
    return slug


def find_parent(path, first_chunks):
    """Return the chunk of the nearest heading above, or else of the introduction."""
    while " > " in path:
        path = path.rsplit(" > ", 1)[0]
        if path in first_chunks:
            return first_chunks[path]
    return first_chunks.get("Introduction")


# --- Splitting ----------------------------------------------------------------

def split_section(blocks):
    """Divide the blocks of a section into parts of at most MAX_WORDS words."""
    small_blocks = [part for block in blocks for part in split_block(block)]
    return group(small_blocks, lambda block: count_words(block.text))


def split_block(block):
    """Split one block that is too long. Every part keeps its page and line."""
    if count_words(block.text) <= MAX_WORDS:
        return [block]

    if block.type == "paragraph":
        sentences = re.split(r"(?<=[.!?])\s+", block.text)
        return [replace(block, text=" ".join(part)) for part in group(sentences, count_words, overlap=1)]

    # Tables, lists and code have one row, item or line of code per line.
    parts = group(block.text.split("\n"), count_words)
    if block.type != "table":
        return [replace(block, text="\n".join(part)) for part in parts]

    # Cut the original table at the same rows and repeat its column names.
    header, *rows = block.original.split("\n")
    result = []
    for part in parts:
        original = "\n".join([header] + rows[:len(part)])
        rows = rows[len(part):]
        result.append(replace(block, text="\n".join(part), original=original))
    return result


def group(items, size, overlap=0):
    """Put items into groups of at most MAX_WORDS. One item that is larger stays whole."""
    groups = [[]]
    for item in items:
        if groups[-1] and sum(map(size, groups[-1])) + size(item) > MAX_WORDS:
            repeated = groups[-1][-overlap:] if overlap else []
            if sum(map(size, repeated)) + size(item) > MAX_WORDS:
                repeated = []  # no room for the overlap
            groups.append(repeated)
        groups[-1].append(item)
    return groups


def count_words(text):
    return len(text.split())
