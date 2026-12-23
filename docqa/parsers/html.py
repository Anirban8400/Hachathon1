"""HTML parser.

Finds the main part of the page, removes menus and banners, and then walks
through the remaining tags from top to bottom.
"""
from bs4 import BeautifulSoup, NavigableString, Tag

from ..models import Block
from .common import SectionBuilder, clean, make_table

NOT_CONTENT = ["script", "style", "noscript", "nav", "footer", "aside", "button", "form"]
HEADINGS = ["h1", "h2", "h3", "h4", "h5", "h6"]


def parse_html(content):
    page = BeautifulSoup(content, "html.parser")
    title = clean(page.title.get_text()) if page.title else ""

    # The content is normally in <main> or <article>. If not, use the whole page.
    main = page.find("main") or page.find("article") or page.body or page
    for tag in main.find_all(NOT_CONTENT):
        tag.decompose()
    for tag in main.select('[class*="cookie"]'):
        tag.decompose()
    # Separate lines, so that "<li>One</li><li>Two</li>" does not become "OneTwo".
    for tag in main.find_all(["br", "p", "li", "div"]):
        tag.insert_before("\n")

    builder = SectionBuilder()
    read_children(main, builder)
    heading_title, sections = builder.result()
    return heading_title or title, sections


def read_children(parent, builder):
    """Add everything inside this tag to the builder."""
    for child in parent.children:
        if type(child) is NavigableString:  # loose text (comments have another type)
            builder.add_block(Block("paragraph", clean(child)))
        elif not isinstance(child, Tag):
            continue
        elif child.name in HEADINGS:
            builder.add_heading(int(child.name[1]), clean(child.get_text()), child.get("id", ""))
        elif child.name == "p":
            builder.add_block(Block("paragraph", clean(child.get_text())))
        elif child.name in ("ul", "ol"):
            builder.add_block(read_list(child))
        elif child.name == "table":
            rows = [[cell.get_text() for cell in row.find_all(["th", "td"])] for row in child.find_all("tr")]
            if rows:
                builder.add_block(make_table(rows))
        elif child.name == "pre":
            builder.add_block(Block("code", child.get_text().strip()))
        else:  # <div>, <section>, ...: look inside
            read_children(child, builder)


def read_list(tag):
    items = []
    for number, item in enumerate(tag.find_all("li", recursive=False), start=1):
        marker = f"{number}." if tag.name == "ol" else "-"
        items.append(f"{marker} {clean(item.get_text())}")
    return Block("list", "\n".join(items))
