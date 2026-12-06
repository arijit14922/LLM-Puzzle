"""Automated evaluation of game paths, scoring, and RAG retrieval."""

import pytest

from game_engine import POINTS_PER_PUZZLE, PUZZLES, evaluate_all, normalize, score_results
from rag import retrieve


def test_five_puzzles_total_fifty_points():
    assert len(PUZZLES) == 5
    assert POINTS_PER_PUZZLE == 10
    assert len(PUZZLES) * POINTS_PER_PUZZLE == 50


def test_all_correct_path():
    results = evaluate_all([puzzle.answers[0] for puzzle in PUZZLES])
    assert results == [True] * 5
    assert score_results(results) == 50


def test_all_wrong_and_mixed_paths():
    assert score_results(evaluate_all(["wrong"] * 5)) == 0
    answers = [puzzle.answers[0] for puzzle in PUZZLES]
    answers[1] = "wrong"
    answers[3] = "wrong"
    assert score_results(evaluate_all(answers)) == 30


def test_answer_variants_and_normalization():
    assert normalize(" A TRAIN!! ") == "a train"
    answers = ["HALT", "Railway platform!", "ten", "train ticket", "A TRAIN"]
    assert score_results(evaluate_all(answers)) == 50


def test_incomplete_path_is_rejected_before_evaluation():
    with pytest.raises(ValueError):
        evaluate_all(["stop"])


def test_rag_retrieves_relevant_signal_context():
    documents = retrieve("red railway signal stop", limit=1)
    assert documents[0]["title"] == "Railway signals"
