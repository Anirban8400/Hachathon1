"""Check the retrieval scores with small examples that you can work out by hand.

Run: python -m pytest tests/test_evaluation.py
"""
from evaluation.retrieval import combine, get_scores, load_questions


def test_scores():
    # b and x are correct. b is at place 2, x is not found: half of them, first one at place 2.
    assert get_scores(["a", "b", "c"], {"b", "x"}) == {"Hit@1": 0, "Recall@5": 0.5, "Recall@10": 0.5, "MRR": 0.5}


def test_correct_passage_below_the_top_5():
    found = ["1", "2", "3", "4", "5", "right"]
    assert get_scores(found, {"right"}) == {"Hit@1": 0, "Recall@5": 0, "Recall@10": 1, "MRR": 1 / 6}


def test_nothing_found():
    assert set(get_scores([], {"a"}).values()) == {0}


def test_combine_prefers_passages_in_both_lists():
    assert combine(["a", "b"], ["b", "c"]) == ["b", "a", "c"]


def test_only_questions_with_an_answer_are_used():
    questions = load_questions("dev")
    assert len(questions) == 47
    assert all(question["type"] != "unanswerable" for question in questions)
