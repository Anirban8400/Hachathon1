"""Measure how well the search finds the right passages.

    python -m evaluation.retrieval                the dev questions, to compare ideas
    python -m evaluation.retrieval --split test   the final score, only at the very end

Every question in data_v2/eval/questions.jsonl lists the passages that contain
the answer. We search for the question and look where those passages end up.
Questions without such a passage (unanswerable and ambiguous ones) are left out.
The result is printed and saved in evaluation/results.
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from docqa.indexer import SearchIndex

QUESTIONS = Path("data_v2/eval/questions.jsonl")
RESULTS = Path("evaluation/results")
LIMIT = 10  # how many results we look at


# --- The scores of one question ------------------------------------------------
# found: the passages from the search, best one first.   right: the correct ones.

def hit_at_1(found, right):
    """1 if the very first result is correct, otherwise 0."""
    return float(found[0] in right) if found else 0.0


def recall(found, right, k):
    """Which part of the correct passages is in the first k results?"""
    return len(right & set(found[:k])) / len(right)


def reciprocal_rank(found, right):
    """1 if the first correct passage is at place 1, 1/2 at place 2, 1/3 at place 3 ..."""
    for place, passage in enumerate(found, start=1):
        if passage in right:
            return 1 / place
    return 0.0


def get_scores(found, right):
    return {
        "Hit@1": hit_at_1(found, right),
        "Recall@5": recall(found, right, 5),
        "Recall@10": recall(found, right, 10),
        "MRR": reciprocal_rank(found, right),
    }


# --- Searching -----------------------------------------------------------------

def combine(first, second):
    """Merge two result lists: a passage gets points for a high place in either list (RRF)."""
    points = {}
    for results in (first, second):
        for place, passage in enumerate(results, start=1):
            points[passage] = points.get(passage, 0) + 1 / (60 + place)
    return sorted(points, key=points.get, reverse=True)


def search_all_ways(index, question):
    """Return {way of searching: passages found}. A passage is (file name, section)."""
    def passages(chunks):
        return [(chunk.file_name, chunk.section) for chunk in chunks]

    meaning = passages(index.search_meaning(question, LIMIT * 2))
    keywords = passages(index.search_keywords(question, LIMIT * 2))
    ways = {"Meaning": meaning, "Keywords": keywords, "Combined": combine(meaning, keywords)}
    return {way: found[:LIMIT] for way, found in ways.items()}


# --- All questions together ----------------------------------------------------

def load_questions(split):
    """Return the questions that have an answer in the documents."""
    questions = []
    for line in QUESTIONS.read_text(encoding="utf-8").splitlines():
        question = json.loads(line)
        # Relevance 2 means: needed for the answer. Relevance 1 is only related.
        question["right"] = {(e["doc"], e["section"]) for e in question["evidence"] if e["relevance"] == 2}
        if question["split"] == split and question["right"]:
            questions.append(question)
    return questions


def average_row(name, scores):
    """One line of a table with the average of each score."""
    averages = [sum(score[key] for score in scores) / len(scores) for key in scores[0]]
    return f"| {name} | {len(scores)} | " + " | ".join(f"{average:.3f}" for average in averages) + " |"


def make_report(split, questions, results):
    header = "| Questions | Hit@1 | Recall@5 | Recall@10 | MRR |\n|---|---|---|---|---|---|"
    lines = [f"# Retrieval scores ({split} questions)", "", "| Search " + header]
    scores = {way: [get_scores(result[way], question["right"]) for question, result in zip(questions, results)]
              for way in results[0]}
    lines += [average_row(way, scores[way]) for way in scores]

    lines += ["", "## Meaning search, per question type", "", "| Type " + header]
    for type in sorted({question["type"] for question in questions}):
        lines.append(average_row(type, [s for q, s in zip(questions, scores["Meaning"]) if q["type"] == type]))

    lines += ["", "## Passages that meaning search did not put in the top 5", ""]
    for question, result in zip(questions, results):
        for file_name, section in sorted(question["right"] - set(result["Meaning"][:5])):
            lines.append(f"- {question['id']} \"{question['question']}\" misses {file_name}: {section}")
    return "\n".join(lines) + "\n"


def main():
    options = argparse.ArgumentParser(description="Measure the search")
    options.add_argument("--split", choices=["dev", "test"], default="dev")
    split = options.parse_args().split

    index = SearchIndex()
    questions = load_questions(split)
    with ThreadPoolExecutor(4) as pool:  # four questions at a time, to save time
        results = list(pool.map(lambda question: search_all_ways(index, question["question"]), questions))

    report = make_report(split, questions, results)
    print(report)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"retrieval_{split}.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
