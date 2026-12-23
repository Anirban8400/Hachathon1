"""Show where a quote comes from: the PDF page or the passage, with the quote marked."""
import html
import re
from pathlib import Path

import pymupdf


def pdf_page(path, page_number, quote):
    """Return a picture (PNG) of the page, with the quote marked in yellow."""
    with pymupdf.open(path) as pdf:
        page = pdf[page_number - 1]
        places = page.search_for(quote, quads=True)
        if places:
            page.add_highlight_annot(places)
        return page.get_pixmap(dpi=120).tobytes("png")


def passage_html(passage, quote):
    """Return the passage as HTML, with the quote marked."""
    # Between two words there may be other signs or a list number ("2. "), as in the quote check.
    words = [re.escape(word) for word in re.findall(r"\w+", quote)]
    match = re.search(r"\W+(?:\d{1,2}\. )?".join(words), passage, re.IGNORECASE) if words else None
    if not match:
        return html.escape(passage)
    before, marked, after = passage[:match.start()], match.group(), passage[match.end():]
    return f"{html.escape(before)}<mark>{html.escape(marked)}</mark>{html.escape(after)}"


def find_file(folder, file_name):
    """Return the path of a document, or None if it is not there."""
    path = Path(folder) / Path(file_name).name
    return path if path.is_file() else None
