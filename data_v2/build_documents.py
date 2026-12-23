"""Turn source/*.md into the final files in raw/ (PDF, HTML, Markdown, TXT).

Run: python build_documents.py
Needs: reportlab, markdown-it-py
"""
import html
import pathlib
import re
import textwrap

from markdown_it import MarkdownIt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph as SplittingParagraph
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = pathlib.Path(__file__).parent
FORMATS = {
    "account_access_guide_v1": "pdf", "account_access_guide_v2": "pdf",
    "configuration_manual_v2": "pdf", "billing_policy_2026": "pdf",
    "security_data_policy_2026": "pdf", "user_guide_v2": "pdf",
    "billing_faq": "html", "password_mfa_faq": "html",
    "troubleshooting_guide": "html", "support_article_calendar_sync": "html",
    "usage_limits": "md", "staging_guide": "md", "sso_setup": "md", "api_developer_guide": "md",
    "release_notes_v2.0": "txt", "release_notes_v2.1": "txt", "error_codes": "txt",
}
MD = MarkdownIt().enable("table")
NAVY, GREY = colors.HexColor("#0d3557"), colors.HexColor("#5b6770")
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=7)
ITEM = ParagraphStyle("item", parent=BODY, leftIndent=20, firstLineIndent=-14, spaceAfter=4)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=9.5, leading=12, spaceAfter=0)
HEAD = {
    1: ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=21, leading=26, spaceAfter=8, textColor=NAVY),
    2: ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=15, leading=19, spaceBefore=14, spaceAfter=6,
                      textColor=NAVY, keepWithNext=1),
    3: ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=12, leading=15, spaceBefore=8, spaceAfter=4,
                      keepWithNext=1),
}


def blocks(text):
    """Yield (kind, value) for the Markdown features used in source/."""
    lines, i = text.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if m := re.match(r"(#+) (.*)", line):
            yield f"h{len(m[1])}", m[2]
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            yield "table", [rows[0]] + rows[2:]
            continue
        elif re.match(r"(- |\d+\. )", line):
            yield "item", line
        elif line.strip():
            yield "p", line
        i += 1


class Paragraph(SplittingParagraph):
    """Stays on one page, so every quote has exactly one page number."""

    def split(self, *_):
        return []


class Pdf(SimpleDocTemplate):
    """Adds bookmarks for the headings."""

    def afterFlowable(self, flowable):
        level = getattr(flowable, "level", None)
        if level:
            key = f"h{id(flowable)}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(), key, level - 1)


def write_pdf(text, out):
    title = text.splitlines()[0].lstrip("# ")
    rich = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False)).replace("`", "")
    story = []
    for kind, value in blocks(text):
        if kind[0] == "h":
            flowable = Paragraph(rich(value), HEAD[int(kind[1])])
            flowable.level = int(kind[1])
            story.append(flowable)
        elif kind == "table":
            table = Table([[Paragraph(f"<b>{rich(c)}</b>" if n == 0 else rich(c), CELL) for c in row]
                           for n, row in enumerate(value)], colWidths=[467 / len(value[0])] * len(value[0]), repeatRows=1)
            table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b8c4cc")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e4edf3")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            story += [Spacer(1, 4), table, Spacer(1, 10)]
        else:
            story.append(Paragraph(rich(re.sub(r"^- ", "\u2022 ", value)), ITEM if kind == "item" else BODY))

    def frame(canvas, doc):
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GREY)
        canvas.drawString(64, A4[1] - 36, "NimbusDesk Documentation")
        canvas.drawRightString(A4[0] - 64, A4[1] - 36, title)
        canvas.drawString(64, 32, "NimbusDesk (fictional product)")
        canvas.drawRightString(A4[0] - 64, 32, f"Page {doc.page}")

    Pdf(str(out), pagesize=A4, leftMargin=64, rightMargin=64, topMargin=62, bottomMargin=58, title=title,
        author="NimbusDesk", invariant=1).build(story, onFirstPage=frame, onLaterPages=frame)


def write_html(text, out):
    title = text.splitlines()[0].lstrip("# ")
    body = re.sub(r"<(h[23])>(.*?)</\1>", lambda m: '<{0} id="{1}">{2}</{0}>'.format(
        m[1], re.sub(r"[^a-z0-9]+", "-", html.unescape(m[2]).lower()).strip("-"), m[2]), MD.render(text))
    out.write_text(f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{html.escape(title)} | NimbusDesk Help</title>
<style>body{{font:16px/1.6 sans-serif;margin:0}}nav,footer,aside{{background:#eee;padding:12px 24px}}main{{max-width:720px;margin:24px auto;padding:0 16px}}</style>
<script>window.helpCentre = {{page: "{out.stem}"}};</script></head>
<body>
<div class="cookie-banner">We use cookies to improve the help centre. <button>Accept</button> <button>Decline</button></div>
<nav><a href="#">Home</a> <a href="#">Guides</a> <a href="#">Billing</a> <a href="#">Contact</a></nav>
<main>
{body}</main>
<aside>Was this page helpful? <button>Yes</button> <button>No</button></aside>
<footer>NimbusDesk is a fictional product. Privacy | Terms | Cookie settings</footer>
</body>
</html>
""", encoding="utf-8", newline="\n")


def write_txt(text, out):
    lines, previous = [], ""
    for kind, value in blocks(text):
        if kind[0] == "h":
            lines += ["", value, {"1": "=", "2": "-", "3": "~"}[kind[1]] * len(value)]
        else:
            if not (kind == previous == "item"):
                lines.append("")
            lines += textwrap.wrap(value, 78, subsequent_indent="  " if kind == "item" else "",
                                   break_on_hyphens=False)
        previous = kind
    out.write_text("\n".join(lines).strip() + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    (ROOT / "raw").mkdir(exist_ok=True)
    for name, kind in FORMATS.items():
        text = (ROOT / "source" / f"{name}.md").read_text(encoding="utf-8")
        out = ROOT / "raw" / f"{name}.{kind}"
        if kind == "md":
            out.write_text(text, encoding="utf-8", newline="\n")
        else:
            {"pdf": write_pdf, "html": write_html, "txt": write_txt}[kind](text, out)
        print("wrote", out.name)
