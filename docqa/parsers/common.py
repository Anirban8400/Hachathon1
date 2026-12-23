"""Small helpers that all parsers share."""
import re

from ..models import Block, Section

LIST_MARKER = re.compile(r"(•|-|\*|\d+[.)])\s+")  # "• ", "- ", "1. "


def clean(text):
    """Turn line breaks and repeated spaces into one space. Words never change."""
    # A line that ends with a hyphen continues without a space: "read-\nonly".
    text = re.sub(r"(?<=\w)-\n\s*(?=\w)", "-", text)
    return re.sub(r"\s+", " ", text).strip()


def make_table(rows, page=None, line=None):
    """Turn rows into a table block. The first row must hold the column names.

    Each row repeats the column names, so a number keeps its meaning:
        Plan: Team | Total storage: 100 GB
    """
    rows = [[clean(cell or "") for cell in row] for row in rows]
    header = rows[0]
    lines = []
    for row in rows[1:]:
        cells = [f"{name}: {cell}" if name else cell for name, cell in zip(header, row) if cell]
        lines.append(" | ".join(cells))
    original = "\n".join("| " + " | ".join(row) + " |" for row in rows)
    return Block("table", "\n".join(lines) or " | ".join(header), page, line, original)


class SectionBuilder:
    """Collects blocks and puts each one under the right heading."""

    def __init__(self):
        self.title = ""
        self.headings = []  # open headings as (level, text)
        self.sections = [Section("Introduction")]  # text before the first heading

    def add_heading(self, level, text, anchor=""):
        # The first top-level heading is the title of the document. Anything above
        # it, such as a page banner, is not a heading that the text belongs to.
        if level == 1 and not self.title:
            self.title = text
            self.headings = []
            self.sections.append(Section("Introduction"))
            return
        # A new heading closes all headings of the same or a deeper level.
        self.headings = [h for h in self.headings if h[0] < level]
        self.headings.append((level, text))
        path = " > ".join(heading for _, heading in self.headings)
        self.sections.append(Section(path, anchor))

    def add_block(self, block):
        if block.text:
            self.sections[-1].blocks.append(block)

    def result(self):
        """Return the title and all sections that contain text."""
        return self.title, [section for section in self.sections if section.blocks]
