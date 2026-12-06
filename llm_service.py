"""LangChain orchestration for Groq narration, adaptive hints, and feedback."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from game_engine import PUZZLES
from rag import context_text


MODEL_NAME = "openai/gpt-oss-20b"


def _model(api_key: str, temperature: float = 0.55) -> ChatGroq:
    return ChatGroq(
        api_key=api_key,
        model=MODEL_NAME,
        temperature=temperature,
        max_tokens=900,
        timeout=35,
        max_retries=1,
    )


def _usage(message: Any) -> dict[str, int]:
    metadata = getattr(message, "usage_metadata", None) or {}
    return {
        "input_tokens": int(metadata.get("input_tokens", 0)),
        "output_tokens": int(metadata.get("output_tokens", 0)),
        "total_tokens": int(metadata.get("total_tokens", 0)),
    }


def generate_journey(api_key: str, player_name: str) -> tuple[dict[str, Any], dict[str, int]]:
    specifications = [
        {
            "id": puzzle.id,
            "station": puzzle.station,
            "title": puzzle.title,
            "question": puzzle.question,
            "retrieved_context": context_text(puzzle.topic),
        }
        for puzzle in PUZZLES
    ]
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You design a coherent, family-friendly Indian Railways text puzzle journey. "
                "Use only the supplied puzzle specifications and retrieved context. Do not reveal, alter, "
                "or guess any answer. Return valid JSON only. Each puzzle must remain easy and solvable.",
            ),
            (
                "human",
                "Player: {player_name}\nPuzzle specifications: {specifications}\n"
                "Return this exact shape: {{\"opening\":\"2 sentence journey opening\",\"puzzles\":["
                "{{\"id\":\"matching id\",\"narrative\":\"2 sentence station scene that leads naturally to the supplied question\","
                "\"hints\":[\"gentle clue without the answer\",\"clearer clue without stating the answer\"]}}]}}. "
                "Include every supplied id exactly once and in the same order.",
            ),
        ]
    )
    response = (prompt | _model(api_key)).invoke(
        {"player_name": player_name, "specifications": json.dumps(specifications)}
    )
    raw_content = response.content if isinstance(response.content, str) else str(response.content)
    raw_content = raw_content.strip()
    if raw_content.startswith("```"):
        raw_content = raw_content.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    message = json.loads(raw_content)
    validate_journey(message)
    return message, _usage(response)


def validate_journey(journey: dict[str, Any]) -> None:
    generated = journey.get("puzzles")
    if not isinstance(journey.get("opening"), str) or not isinstance(generated, list):
        raise ValueError("The model returned an invalid journey structure.")
    if [item.get("id") for item in generated] != [puzzle.id for puzzle in PUZZLES]:
        raise ValueError("The generated journey did not preserve all puzzle IDs in order.")
    for item in generated:
        if not isinstance(item.get("narrative"), str) or not item["narrative"].strip():
            raise ValueError("A generated puzzle narrative is missing.")
        if not isinstance(item.get("hints"), list) or len(item["hints"]) < 2:
            raise ValueError("Two progressive hints are required for each puzzle.")


def adaptive_hint(api_key: str, puzzle_index: int, previous_hints: int) -> tuple[str, dict[str, int]]:
    puzzle = PUZZLES[puzzle_index]
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an Indian Railways puzzle guide. Give one concise hint. Never state the final answer, "
                "never evaluate a player's answer, and never change the puzzle. Ground the hint in the retrieved context.",
            ),
            (
                "human",
                "Puzzle: {question}\nContext: {context}\nHints already requested: {hint_count}. "
                "Make this hint progressively clearer in one or two sentences.",
            ),
        ]
    )
    message = (prompt | _model(api_key, 0.35)).invoke(
        {"question": puzzle.question, "context": context_text(puzzle.topic), "hint_count": previous_hints}
    )
    return str(message.content), _usage(message)


def completion_feedback(api_key: str, player_name: str, score: int, missed: list[int]) -> tuple[str, dict[str, int]]:
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are a concise Indian Railways puzzle coach. Python has already fixed the score; never change it."),
            (
                "human",
                "Player {player_name} scored {score}/50. Missed question numbers: {missed}. "
                "Give two encouraging sentences and one practical improvement tip.",
            ),
        ]
    )
    message = (prompt | _model(api_key, 0.4)).invoke(
        {"player_name": player_name, "score": score, "missed": missed or "none"}
    )
    return str(message.content), _usage(message)
