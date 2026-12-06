"""Deterministic game rules. The LLM never decides correctness or scoring."""

from __future__ import annotations

import re
from dataclasses import dataclass


POINTS_PER_PUZZLE = 10


@dataclass(frozen=True)
class Puzzle:
    id: str
    station: str
    title: str
    question: str
    answers: tuple[str, ...]
    explanation: str
    topic: str


PUZZLES = (
    Puzzle(
        "signal",
        "New Delhi",
        "The signal challenge",
        "A signal ahead is glowing red. What must the train do?",
        ("stop", "halt"),
        "A red railway signal means the train must stop.",
        "railway signal safety red stop",
    ),
    Puzzle(
        "platform",
        "Chhatrapati Shivaji Maharaj Terminus",
        "The boarding clue",
        "What is the railway area beside the tracks where passengers board a train called?",
        ("platform", "railway platform"),
        "Passengers normally board and leave trains from a platform.",
        "station platform passengers boarding",
    ),
    Puzzle(
        "coaches",
        "Howrah Junction",
        "The coach sequence",
        "The coach numbers are 2, 4, 6, and 8. What number should be on the next coach?",
        ("10", "ten"),
        "The sequence increases by 2, so the next number is 10.",
        "train coaches number sequence",
    ),
    Puzzle(
        "ticket",
        "Chennai Central",
        "The travel document",
        "What document must a passenger have for an authorized train journey?",
        ("ticket", "railway ticket", "train ticket", "valid ticket"),
        "A valid railway ticket authorizes the passenger's journey.",
        "passenger reservation railway ticket journey",
    ),
    Puzzle(
        "train",
        "KSR Bengaluru City",
        "The final railway riddle",
        "I carry passengers in coaches, run on rails, and stop at stations. What am I?",
        ("train", "a train", "railway train"),
        "A train travels on rails, carries passengers in coaches, and serves stations.",
        "train rails coaches stations",
    ),
)


def normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def is_correct(answer: str, puzzle: Puzzle) -> bool:
    cleaned = normalize(answer)
    return any(cleaned == normalize(valid) for valid in puzzle.answers)


def evaluate_all(answers: list[str]) -> list[bool]:
    if len(answers) != len(PUZZLES) or any(not answer.strip() for answer in answers):
        raise ValueError("All five answers are required before evaluation.")
    return [is_correct(answer, puzzle) for answer, puzzle in zip(answers, PUZZLES)]


def score_results(results: list[bool]) -> int:
    if len(results) != len(PUZZLES):
        raise ValueError("A result is required for every puzzle.")
    return sum(results) * POINTS_PER_PUZZLE
