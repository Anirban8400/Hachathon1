"""One parser per file format.

Every parser is a function that takes the content of a file (bytes)
and returns (title, sections).
"""
from .html import parse_html
from .markdown import parse_markdown
from .pdf import parse_pdf
from .text import parse_text

PARSERS = {
    ".pdf": parse_pdf,
    ".html": parse_html,
    ".htm": parse_html,
    ".md": parse_markdown,
    ".txt": parse_text,
}
