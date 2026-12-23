"""PDF parser.

A PDF only stores text and positions, so we have to work out what is a
heading, a table, or a page header that repeats on every page.
"""
import re
from collections import Counter

import pymupdf

from ..models import Block
from .common import LIST_MARKER, SectionBuilder, clean, make_table


def parse_pdf(content):
    with pymupdf.open(stream=content, filetype="pdf") as pdf:
        if pdf.needs_pass:
            raise ValueError("the PDF is protected with a password")

        pages = [read_text_blocks(page) for page in pdf]
        if not any(pages):
            raise ValueError("no text found, the PDF is probably a scan")

        repeated = find_repeated_text(pages)
        get_level = make_heading_finder(pdf, pages)
        builder = SectionBuilder()
        list_items = []        # list items that we have not added yet
        previous_table = None  # rows of the last table, if nothing came after it

        for number, (page, blocks) in enumerate(zip(pdf, pages), start=1):
            tables = [(pymupdf.Rect(table.bbox), table.extract()) for table in page.find_tables().tables]
            tables_done = []

            def close_list():
                """Add the collected list items as one block."""
                if list_items:
                    builder.add_block(Block("list", "\n".join(list_items), page=number))
                    list_items.clear()

            for block in blocks:
                if position_key(block) in repeated:
                    continue  # page header or footer

                # Text inside a table: add the whole table once, skip its words.
                table = next((t for t in tables if t[0].contains(middle(block["box"]))), None)
                if table:
                    if table not in tables_done:
                        close_list()
                        previous_table = repeat_header(table[1], previous_table)
                        builder.add_block(make_table(previous_table, page=number))
                        tables_done.append(table)
                    continue
                previous_table = None

                level = get_level(number, block)
                if level:
                    close_list()
                    builder.add_heading(level, block["text"])
                elif LIST_MARKER.match(block["text"]):
                    list_items.append(block["text"])
                else:
                    close_list()
                    builder.add_block(Block("paragraph", block["text"], page=number))
            close_list()  # a block never crosses pages, so its page number is exact

        title, sections = builder.result()
        return title or (pdf.metadata.get("title") or ""), sections


def read_text_blocks(page):
    """Return the text blocks of a page with position and font size."""
    blocks = []
    for block in page.get_text("dict")["blocks"]:
        lines = block.get("lines", [])  # pictures have no lines
        text = clean("\n".join("".join(span["text"] for span in line["spans"]) for line in lines))
        if text:
            blocks.append({
                "text": text,
                "box": pymupdf.Rect(block["bbox"]),
                "size": round(lines[0]["spans"][0]["size"], 1),
                "page_height": page.rect.height,
            })
    return blocks


def middle(box):
    return pymupdf.Point((box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2)


def position_key(block):
    """Text and height on the page. Digits become #, so "Page 1" equals "Page 2"."""
    return re.sub(r"\d+", "#", block["text"]), round(block["box"].y0)


def find_repeated_text(pages):
    """Find headers and footers: same text, same place, at the edge of 2+ pages."""
    counts = Counter()
    for blocks in pages:
        for block in blocks:
            top, bottom = 0.08 * block["page_height"], 0.92 * block["page_height"]
            if block["box"].y1 < top or block["box"].y0 > bottom:
                counts[position_key(block)] += 1
    return {key for key, count in counts.items() if count > 1}


def make_heading_finder(pdf, pages):
    """Return a function that gives the heading level of a block (0 = no heading)."""
    # Best case: the PDF has bookmarks that name every heading and its page.
    bookmarks = {(page, clean(text)): level for level, text, page in pdf.get_toc()}
    if bookmarks:
        return lambda page, block: bookmarks.get((page, block["text"]), 0)

    # Otherwise, text that is larger than the normal text is a heading.
    characters = Counter()
    for blocks in pages:
        for block in blocks:
            characters[block["size"]] += len(block["text"])
    normal_size = characters.most_common(1)[0][0]
    larger_sizes = sorted((size for size in characters if size > normal_size + 0.5), reverse=True)
    levels = {size: level for level, size in enumerate(larger_sizes, start=1)}
    return lambda page, block: levels.get(block["size"], 0)


def repeat_header(rows, previous_rows):
    """Give a table that continues on a new page the column names it started with.

    previous_rows is only set when the last thing we read was also a table.
    """
    if previous_rows and len(previous_rows[0]) == len(rows[0]) and previous_rows[0] != rows[0]:
        return [previous_rows[0]] + rows
    return rows
