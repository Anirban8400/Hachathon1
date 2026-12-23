"""TXT parser.

Plain text has no real headings, so we look for lines that are underlined:

    BILLING ERRORS
    --------------

If a file has no underlined lines, lines in CAPITALS count as headings.
"""
import re

from ..models import Block
from .common import LIST_MARKER, SectionBuilder, clean

UNDERLINE = re.compile(r"(=|-|~)\1{2,}")  # at least three equal signs
LEVELS = {"=": 1, "-": 2, "~": 3}


def parse_text(content):
    lines = content.decode("utf-8-sig").splitlines()
    builder = SectionBuilder()
    has_underlines = any(is_underlined(lines, i) for i in range(len(lines)))
    paragraph = []     # lines of the paragraph we are reading
    first_line = 1     # line number where that paragraph starts

    # The extra empty line at the end closes the last paragraph.
    for i, line in enumerate(lines + [""]):
        text = line.strip()

        if has_underlines and i > 0 and is_underlined(lines, i - 1):
            continue  # this is the underline itself; its heading is already added

        level = heading_level(lines, i, has_underlines, builder)
        if text and not level:
            if not paragraph:
                first_line = i + 1
            paragraph.append(line)
            continue

        # An empty line or a heading ends the current paragraph.
        if paragraph:
            builder.add_block(make_block(paragraph, first_line))
            paragraph = []
        if level:
            builder.add_heading(level, text)

    return builder.result()


def is_underlined(lines, i):
    """True if line i has text and the line below it is an underline."""
    return (i + 1 < len(lines) and bool(lines[i].strip())
            and not UNDERLINE.fullmatch(lines[i].strip())
            and bool(UNDERLINE.fullmatch(lines[i + 1].strip())))


def heading_level(lines, i, has_underlines, builder):
    """Return 1, 2 or 3 if line i is a heading, otherwise 0."""
    if i >= len(lines) or not lines[i].strip():
        return 0
    if has_underlines:
        return LEVELS[lines[i + 1].strip()[0]] if is_underlined(lines, i) else 0

    # No underlines in this file: look for a line that stands alone.
    alone = (i == 0 or not lines[i - 1].strip()) and (i + 1 == len(lines) or not lines[i + 1].strip())
    if not alone:
        return 0
    if not any(line.strip() for line in lines[:i]):
        return 1  # the first line of the file is the title
    return 2 if lines[i].strip().isupper() else 0


def make_block(lines, line_number):
    """Join wrapped lines into one paragraph, or into the items of a list."""
    if not LIST_MARKER.match(lines[0].strip()):
        return Block("paragraph", clean("\n".join(lines)), line=line_number)
    items = []
    for line in lines:
        if LIST_MARKER.match(line.strip()):
            items.append(line)
        else:  # the item continues on this line
            items[-1] += "\n" + line
    return Block("list", "\n".join(clean(item) for item in items), line=line_number)
