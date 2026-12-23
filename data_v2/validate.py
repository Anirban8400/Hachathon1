"""Check eval/ against the finished files in raw/ (not against source/).

Run: python validate.py
Needs: pymupdf, beautifulsoup4
"""
import collections
import csv
import json
import pathlib
import re
import sys

import pymupdf
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).parent


def norm(text):
    return re.sub(r"\s+", " ", text.replace("`", "").replace("**", "")).strip()


def pages(path):
    if path.suffix == ".pdf":
        with pymupdf.open(path) as pdf:
            return [norm(p.get_text()) for p in pdf]
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        main = BeautifulSoup(text, "html.parser").main
        text = "\n".join(e.get_text() for e in main.find_all(["h1", "h2", "h3", "p", "li"]))
    return [norm(text)]


docs = {p.name: pages(p) for p in sorted((ROOT / "raw").iterdir())}
corpus = " ".join(" ".join(p) for p in docs.values()).lower()
questions = [json.loads(line) for line in (ROOT / "eval/questions.jsonl").read_text(encoding="utf-8").splitlines()]
labels = json.loads((ROOT / "eval/conflicts.json").read_text(encoding="utf-8"))
with open(ROOT / "eval/documents.csv", encoding="utf-8-sig", newline="") as f:
    metadata = list(csv.DictReader(f))
errors = []


def check(where, item):
    text = docs[item["doc"]]
    if norm(item["quote"]) not in (text[item["page"] - 1] if item["page"] else text[0]):
        errors.append(f"{where}: quote not found in {item['doc']}: {item['quote']}")
    for heading in item["section"].split(" > "):
        if norm(heading) not in " ".join(text):
            errors.append(f"{where}: section not found in {item['doc']}: {heading}")


for kind in ("conflicts", "look_alikes"):
    for pair in labels[kind]:
        for side in pair["sides"]:
            check(pair["id"], side)

splits, quote_splits = collections.defaultdict(set), collections.defaultdict(set)
for q in questions:
    splits[q["group"]].add(q["split"])
    answerable = q["type"] not in ("ambiguous", "unanswerable")
    if answerable != any(e["relevance"] == 2 for e in q["evidence"]):
        errors.append(f"{q['id']}: evidence does not fit type {q['type']}")
    for e in q["evidence"]:
        check(q["id"], e)
        if e["relevance"] == 2:
            quote_splits[e["doc"], e["quote"]].add(q["split"])
    for term in q.get("absent_terms", []):
        if term in corpus:
            errors.append(f"{q['id']}: '{term}' appears in the documents")

errors += [f"group {g} is in both splits" for g, s in splits.items() if len(s) > 1]
errors += [f"answer passage is in both splits: {q}" for q, s in quote_splits.items() if len(s) > 1]
if len({q["question"].lower() for q in questions}) != len(questions):
    errors.append("a question appears twice")
missing = {c["id"] for c in labels["conflicts"]} - {q.get("conflict_id") for q in questions}
missing |= {c["id"] for c in labels["look_alikes"]} - {q.get("look_alike_id") for q in questions}
errors += [f"{m} has no question" for m in sorted(missing)]
if {m["file"] for m in metadata} != set(docs):
    errors.append("documents.csv does not match raw/")
for m in metadata:
    start = docs[m["file"]][0][:300]
    for key in ("title", "version", "date"):
        if m[key] != "unknown" and m[key] not in start:
            errors.append(f"{m['file']}: {key} {m[key]} is not at the start of the document")

print(f"{len(docs)} documents, {len(corpus.split())} words, {len(questions)} questions")
counts = collections.Counter((q["type"], q["split"]) for q in questions)
print(f"  {'type':15}{'dev':>5}{'test':>6}")
for t in dict.fromkeys(q["type"] for q in questions):
    print(f"  {t:15}{counts[t, 'dev']:>5}{counts[t, 'test']:>6}")
print(f"  {'total':15}{sum(q['split'] == 'dev' for q in questions):>5}{sum(q['split'] == 'test' for q in questions):>6}")
print("\n".join(errors) if errors else "All checks passed")
sys.exit(bool(errors))
