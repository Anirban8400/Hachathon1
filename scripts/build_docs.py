from pathlib import Path
import csv, fitz, re, textwrap, html
from reportlab.pdfgen.canvas import Canvas

D=Path('data')
M=D/'metadata'
S=D/'source'
R=D/'raw'

for p in (S,R):
    p.mkdir(parents=True,exist_ok=True)

def read(name):
    with (M/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

facts=read('facts.csv')
docs=read('documents.csv')

assert len(facts)==50
assert len(docs)==12

rules={
'C1':('version','F004','Show both thresholds and prefer the newer guide.'),
'C2':('date','F023','Show both windows and prefer the newer policy.'),
'C3':('environment','','Ask whether production or staging applies.'),
'C4':('contradiction','','Cite both timeouts and leave the conflict unresolved.'),
'C5':('version','F040','Compare both limits and prefer the latest release.'),
'N1':('role','','Distinguish administrators from other users.'),
'N2':('subscription','','Distinguish monthly and annual billing.'),
'N3':('plan','','Distinguish Starter and Pro storage.')}

pairs=[]

for k,(kind,pref,action) in rules.items():
    a,b=[x for x in facts if x['pair_id']==k]
    pairs.append([k,a['fact_id'],b['fact_id'],kind,k in ('C1','C2','C4','C5'),pref,action])

if not (M/'conflicts.csv').exists():
    with (M/'conflicts.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow('conflict_id fact_a_id fact_b_id conflict_type is_conflict preferred_fact expected_behavior'.split())
        w.writerows(pairs)

assert {(r['conflict_id'],r['fact_a_id'],r['fact_b_id']) for r in read('conflicts.csv')}=={tuple(x[:3]) for x in pairs}

phrases={
'F001':'Local account access is suspended after {}.',
'F004':'A local account locks after {}.',
'F005':'Access returns automatically after {}.',
'F006':'Administrators can restore access from {}.',
'F018':'The required role is {}.',
'F019':'Use {} for federation.',
'F020':'1. Import the identity provider metadata in {} format.',
'F021':'2. Map NameID to the {} field.',
'F022':'3. Before enforcing SSO, complete this check - {}.',
'F023':'Annual subscribers may request a refund within {}.',
'F027':'For annual plans, submit your refund request within {}.',
'F032':'Each production upload can be up to {}.',
'F040':'The new production upload ceiling is {} per file.'
}

def clean(t):
    return ' '.join(t.lower().split())

for d in docs:
    name=d['document']
    rows=[x for x in facts if x['document']==name]
    assert rows

    out=R/name
    title='NimbusDesk - '+d['title']
    lines=['# '+title]

    if d['version']:
        lines.append('Version: '+d['version'])

    if d['date']:
        lines.append('Effective date: '+d['date'])

    prev=''

    for x in rows:
        sec=x['section']

        if sec!=prev:
            for i,h in enumerate(sec.split(' > ')):
                lines.append('#'*(2+i)+' '+h)
            prev=sec

        if x['fact_id']=='F033':
            lines.extend(['| Plan | Storage |','|---|---|'])

        if sec=='Storage by plan':
            lines.append('| '+x['scope']+' | '+x['value']+' |')
        else:
            lines.append(phrases.get(x['fact_id'],x['scope']+' - '+x['fact']+': {}.').format(x['value']))

    md='\n\n'.join(lines).replace('|\n\n|','|\n|')+'\n'

    (S/out.with_suffix('.md').name).write_text(md,encoding='utf-8')

    if out.suffix=='.pdf':
        c=Canvas(str(out),pagesize=(595,842))
        c.setTitle(title)
        c.setFillColorRGB(.05,.21,.34)
        c.drawString(42,805,'NIMBUSDESK    /    SUPPORT LIBRARY')
        y=755

        for line in lines:
            head=line.startswith('#')
            c.setFont('Helvetica-Bold' if head else 'Helvetica',15 if head else 11)

            for part in textwrap.wrap(line.lstrip('# '),75):
                c.drawString(42,y,part)
                y-=17

            y-=10

        assert y>50
        c.drawString(42,30,'NimbusDesk   |   Page 1')
        c.save()

        with fitz.open(out) as pdf:
            body=pdf[0].get_text()

    elif out.suffix=='.html':
        page='<meta charset="utf-8"><title>'+html.escape(title)+'</title><nav>Home / Support</nav><main>'

        for line in lines:
            tag='h'+str(line.count('#')) if line.startswith('#') else 'p'
            page+=f'<{tag}>'+html.escape(line.lstrip('# '))+f'</{tag}>'

        out.write_text(page+'</main><footer>NimbusDesk Help Center</footer>',encoding='utf-8')
        body=html.unescape(re.sub('<[^>]*>',' ',out.read_text(encoding='utf-8')))

    else:
        out.write_text(md if out.suffix=='.md' else re.sub('^#+ ','',md,flags=re.M),encoding='utf-8')
        body=out.read_text(encoding='utf-8')

    for x in rows:
        assert clean(x['value']) in clean(body),x['fact_id']

    print('OK',name)

print('PASS - 12 documents, 50 values, 8 pairs')
