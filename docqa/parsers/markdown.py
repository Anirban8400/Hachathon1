"""Markdown parser.

markdown-it-py splits the file into tokens such as heading_open, inline (the
text itself) and table_open. We walk through them from top to bottom.
"""
from markdown_it import MarkdownIt

from ..models import Block
from .common import SectionBuilder, clean, make_table

# html=False keeps HTML tags inside Markdown as normal text, so nothing is lost.
READER = MarkdownIt("commonmark", {"html": False}).enable("table")


def plain_text(token):
    """Return the text of a token without Markdown signs such as ** and `."""
    parts = []
    for child in token.children:
        parts.append("\n" if child.type in ("softbreak", "hardbreak") else child.content)
    return clean("".join(parts))


def parse_markdown(content):
    builder = SectionBuilder()
    heading_level = 0   # above 0 while we are inside a heading
    list_depth = 0      # above 0 while we are inside a list
    list_items = []
    marker = ""         # "-" or "1." of the current list item
    table_rows = None   # a list while we are inside a table
    start_line = 1      # where the current list or table starts

    for token in READER.parse(content.decode("utf-8-sig")):
        line = token.map[0] + 1 if token.map else None

        if token.type == "heading_open":
            heading_level = int(token.tag[1])  # "h2" -> 2
        elif token.type == "heading_close":
            heading_level = 0

        elif token.type in ("bullet_list_open", "ordered_list_open"):
            if list_depth == 0:
                list_items, start_line = [], line
            list_depth += 1
        elif token.type == "list_item_open":
            marker = f"{token.info}." if token.info else "-"
        elif token.type in ("bullet_list_close", "ordered_list_close"):
            list_depth -= 1
            if list_depth == 0:
                builder.add_block(Block("list", "\n".join(list_items), line=start_line))

        elif token.type == "table_open":
            table_rows, start_line = [], line
        elif token.type == "tr_open":
            table_rows.append([])
        elif token.type == "table_close":
            builder.add_block(make_table(table_rows, line=start_line))
            table_rows = None

        elif token.type in ("fence", "code_block"):
            builder.add_block(Block("code", token.content.strip(), line=line))

        elif token.type == "inline":  # the text of whatever is open right now
            text = plain_text(token)
            if heading_level:
                builder.add_heading(heading_level, text)
            elif table_rows is not None:
                table_rows[-1].append(text)
            elif list_depth:
                list_items.append(f"{marker} {text}")
            else:
                builder.add_block(Block("paragraph", text, line=line))

    return builder.result()
