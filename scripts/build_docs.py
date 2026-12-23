"""Render data/source/*.md into the published formats in data/raw/ and check the result.

Run the scripts in this order:
    python scripts/generate_facts.py
    python scripts/generate_conflicts.py
    python scripts/generate_documents.py
    python scripts/build_docs.py

data/source is the only input for the text. This script never rewrites it.
"""
import csv
import html
import re
import textwrap
from pathlib import Path

import pymupdf
from reportlab.pdfgen.canvas import Canvas

D = Path('data')
M = D / 'metadata'
S = D / 'source'
R = D / 'raw'
R.mkdir(parents=True, exist_ok=True)


def read(name):
    with (M / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def clean(t):
    return ' '.join(t.lower().split())


def parse(md):
    """Markdown -> blocks: ('h', level, text), ('p', text), ('li', marker, text), ('table', rows)."""
    blocks = []
    for line in md.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith('#'):
            level = len(s) - len(s.lstrip('#'))
            blocks.append(('h', level, s.lstrip('# ')))
        elif s.startswith('|'):
            cells = [c.strip() for c in s.strip('|').split('|')]
            if all(re.fullmatch('-+', c) for c in cells):
                continue
            if blocks and blocks[-1][0] == 'table':
                blocks[-1][1].append(cells)
            else:
                blocks.append(('table', [cells]))
        elif re.match(r'(\d+\.|-) ', s):
            marker, text = s.split(' ', 1)
            blocks.append(('li', marker, text))
        else:
            blocks.append(('p', s))
    return blocks


def sections(blocks):
    """{'A > B': text} using the same path format as facts.csv."""
    out, path = {}, []
    for b in blocks:
        if b[0] == 'h':
            if b[1] >= 2:
                path = path[:b[1] - 2] + [b[2]]
                key = ' > '.join(path)
                assert key not in out, f'section appears twice: {key}'
                out[key] = ''
        elif path:
            text = ' '.join(' '.join(r) for r in b[1]) if b[0] == 'table' else b[-1]
            out[' > '.join(path)] += ' ' + text
    return out


def write_pdf(out, title, blocks):
    c = Canvas(str(out), pagesize=(595, 842), invariant=1)  # invariant: same input, same bytes
    c.setTitle(title)
    c.setFillColorRGB(.05, .21, .34)
    c.setFont('Helvetica', 9)
    c.drawString(42, 805, 'NIMBUSDESK    /    SUPPORT LIBRARY')
    y = 755

    def text(t, font='Helvetica', size=11, x=42):
        nonlocal y
        c.setFont(font, size)
        for part in textwrap.wrap(t, 80):
            c.drawString(x, y, part)
            y -= 17

    for b in blocks:
        if b[0] == 'h':
            text(b[2], 'Helvetica-Bold', {1: 18, 2: 15}.get(b[1], 13))
        elif b[0] == 'p':
            text(b[1])
        elif b[0] == 'li':
            text(b[1] + ' ' + b[2], x=52)
        else:
            for i, row in enumerate(b[1]):
                c.setFont('Helvetica-Bold' if i == 0 else 'Helvetica', 11)
                for j, cell in enumerate(row):
                    c.drawString(42 + j * 180, y, cell)
                y -= 17
        y -= 8
    assert y > 50, f'{out.name} does not fit on one page'
    c.setFont('Helvetica', 9)
    c.drawString(42, 30, 'NimbusDesk   |   Page 1')
    c.save()


def write_html(out, title, doc, blocks):
    e = html.escape
    page = ['<!DOCTYPE html>', '<html lang="en">', '<head>', '<meta charset="utf-8">', f'<title>{e(title)}</title>']
    if doc['version']:
        page.append(f'<meta name="version" content="{e(doc["version"])}">')
    if doc['date']:
        page.append(f'<meta name="effective-date" content="{e(doc["date"])}">')
    page += ['</head>', '<body>', '<nav>Home / Support</nav>', '<main>']
    for b in blocks:
        if b[0] == 'h':
            page.append(f'<h{b[1]}>{e(b[2])}</h{b[1]}>')
        elif b[0] == 'p':
            page.append(f'<p>{e(b[1])}</p>')
        elif b[0] == 'li':
            page.append(f'<p>{e(b[1] + " " + b[2])}</p>')
        else:
            page.append('<table>')
            for i, row in enumerate(b[1]):
                tag = 'th' if i == 0 else 'td'
                page.append('<tr>' + ''.join(f'<{tag}>{e(cell)}</{tag}>' for cell in row) + '</tr>')
            page.append('</table>')
    page += ['</main>', '<footer>NimbusDesk Help Center</footer>', '</body>', '</html>']
    out.write_text('\n'.join(page) + '\n', encoding='utf-8', newline='\n')


def published_text(out):
    if out.suffix == '.pdf':
        with pymupdf.open(out) as pdf:
            return ' '.join(page.get_text() for page in pdf)
    text = out.read_text(encoding='utf-8')
    return html.unescape(re.sub('<[^>]*>', ' ', text)) if out.suffix == '.html' else text


facts = read('facts.csv')
docs = read('documents.csv')
conflicts = read('conflicts.csv')

assert len(facts) == 50
assert len(docs) == 12
by_id = {x['fact_id']: x for x in facts}

# conflicts.csv must be regenerated whenever facts.csv changes
for r in conflicts:
    for side in 'ab':
        fact = by_id[r[f'fact_{side}_id']]
        assert fact['pair_id'] == r['conflict_id'], r['conflict_id']
        for col in ('document', 'value', 'scope', 'version', 'date'):
            assert fact[col] == r[f'{col}_{side}'], f"{r['conflict_id']}: {col} is stale, run generate_conflicts.py"
    # a real conflict is about the same scope; a different scope is not a conflict
    assert (r['is_conflict'] == 'True') == (r['scope_a'] == r['scope_b']), r['conflict_id']

for d in docs:
    name = d['document']
    rows = [x for x in facts if x['document'] == name]
    assert rows

    out = R / name
    md = (S / name).with_suffix('.md').read_text(encoding='utf-8')
    blocks = parse(md)
    title = 'NimbusDesk - ' + d['title']
    assert blocks[0] == ('h', 1, title), f'{name}: title'
    assert not d['version'] or 'Version: ' + d['version'] in md, f'{name}: version'
    assert not d['date'] or 'Effective date: ' + d['date'] in md, f'{name}: date'

    if out.suffix == '.pdf':
        write_pdf(out, title, blocks)
    elif out.suffix == '.html':
        write_html(out, title, d, blocks)
    elif out.suffix == '.md':
        out.write_text(md, encoding='utf-8', newline='\n')
    else:
        out.write_text(re.sub('^#+ ', '', md, flags=re.M), encoding='utf-8', newline='\n')

    found = sections(blocks)
    body = clean(published_text(out))
    assert {x['section'] for x in rows} <= set(found), f'{name}: section missing'
    for x in rows:
        assert clean(x['value']) in clean(found[x['section']]), f"{x['fact_id']} is not in section {x['section']}"
        assert clean(x['value']) in body, f"{x['fact_id']} is missing from {name}"
    print('OK', name)

print(f'PASS - {len(docs)} documents, {len(facts)} values, {len(conflicts)} pairs')
