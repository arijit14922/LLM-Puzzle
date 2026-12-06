"""RailQuest India — an LLM + RAG text puzzle capstone project."""

from __future__ import annotations

import os
import time

import streamlit as st

from game_engine import POINTS_PER_PUZZLE, PUZZLES, evaluate_all, score_results


MODEL_NAME = "openai/gpt-oss-20b"


def generate_journey_live(api_key: str, player_name: str):
    """Delay heavy LangChain imports until the player starts generation."""
    from llm_service import generate_journey

    return generate_journey(api_key, player_name)


def request_hint_live(api_key: str, puzzle_index: int, previous_hints: int):
    from llm_service import adaptive_hint

    return adaptive_hint(api_key, puzzle_index, previous_hints)


def completion_feedback_live(api_key: str, player_name: str, score: int, missed: list[int]):
    from llm_service import completion_feedback

    return completion_feedback(api_key, player_name, score, missed)


def get_secret(name: str) -> str:
    try:
        return str(st.secrets.get(name, ""))
    except FileNotFoundError:
        return ""


def active_api_key(typed_key: str = "") -> str:
    return typed_key.strip() or os.getenv("GROQ_API_KEY", "").strip() or get_secret("GROQ_API_KEY").strip()


def initialize_state() -> None:
    defaults = {
        "journey": None,
        "submitted": False,
        "answers": [],
        "results": [],
        "score": 0,
        "hints": {},
        "hint_requests": 0,
        "token_total": 0,
        "started_at": None,
        "feedback": "",
        "error": "",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def reset_game() -> None:
    for key in [
        "journey", "submitted", "answers", "results", "score", "hints",
        "hint_requests", "token_total", "started_at", "feedback", "error",
    ]:
        st.session_state.pop(key, None)
    for index in range(len(PUZZLES)):
        st.session_state.pop(f"answer_{index}", None)


def friendly_error(exc: Exception) -> str:
    text = str(exc)
    if "401" in text or "authentication" in text.casefold():
        return "The Groq API key was rejected. Check the key and try again."
    if "402" in text:
        return "Groq returned HTTP 402. Check the Groq account or project limits."
    if "429" in text or "rate limit" in text.casefold():
        return "The Groq rate limit was reached. Wait briefly and try again."
    return "The live model could not complete the request. Please try again."


st.set_page_config(page_title="RailQuest India", page_icon="🚆", layout="wide")
st.html("""
<style>
.hero{padding:1.45rem 1.7rem;border:1px solid #b7d3e8;border-radius:18px;background:linear-gradient(135deg,#fff,#e8f5ff);box-shadow:0 8px 24px #1d4f7a18;margin-bottom:1rem}
.hero h1{margin:0;color:#123f68;font-family:Georgia,serif}.hero p{color:#284e6f;font-size:1.05rem;font-weight:500;margin:.35rem 0 0}
.score{padding:1.2rem;border-radius:16px;background:linear-gradient(135deg,#e8f8ef,#eef7ff);border:1px solid #9fcbb1;text-align:center}.score h2{color:#14532d;margin:0;font-size:2.2rem}
</style>
""")

initialize_state()

with st.sidebar:
    st.header("Journey controls")
    player_name = st.text_input("Player name", value="Traveller", key="player_name")
    typed_key = st.text_input("Groq API key", type="password", key="typed_api_key")
    api_key = active_api_key(typed_key)
    st.caption(f"Model: `{MODEL_NAME}`")
    st.badge("LangChain orchestration", color="blue")
    st.badge("RAG-grounded prompts", color="green")
    st.metric("Questions", len(PUZZLES))
    st.metric("Points available", len(PUZZLES) * POINTS_PER_PUZZLE)
    st.metric("AI hint requests", st.session_state.hint_requests)
    st.metric("Tracked tokens", st.session_state.token_total)
    st.button("Restart journey", on_click=reset_game, icon=":material/refresh:", width="stretch")

st.html(
    '<div class="hero"><h1>🚆 RailQuest India</h1>'
    '<p>A five-station text puzzle journey generated with LangChain, Groq, and retrieval-augmented generation.</p></div>'
)

if not api_key:
    st.warning(
        "Enter a Groq API key in the sidebar to start, or configure GROQ_API_KEY in the deployment secrets.",
        icon=":material/key:",
    )
    st.stop()

if st.session_state.journey is None:
    st.write(
        "Start a live AI-generated journey. The model creates the station scenes and hints; "
        "the Python engine preserves the five fixed solutions and scores all answers together."
    )
    if st.button("Generate my puzzle journey", type="primary", icon=":material/train:"):
        try:
            with st.spinner("Retrieving railway context and generating five station scenes..."):
                journey, usage = generate_journey_live(api_key, player_name.strip() or "Traveller")
            st.session_state.journey = journey
            st.session_state.token_total += usage["total_tokens"]
            st.session_state.started_at = time.time()
            st.rerun()
        except Exception as exc:
            st.error(friendly_error(exc), icon=":material/error:")
    st.stop()

journey = st.session_state.journey
st.info(journey["opening"], icon=":material/route:")

if not st.session_state.submitted:
    st.caption(
        "You may request AI hints before answering. Answers are never checked during entry; "
        "all five are evaluated only after final submission."
    )

    st.subheader("AI hint desk")
    with st.container(horizontal=True, vertical_alignment="bottom"):
        hint_index = st.selectbox(
            "Choose a puzzle",
            range(len(PUZZLES)),
            format_func=lambda index: f"{index + 1}. {PUZZLES[index].station}",
            key="hint_puzzle",
        )
        request_hint = st.button("Ask for an adaptive hint", icon=":material/lightbulb:")
    if request_hint:
        previous = len(st.session_state.hints.get(hint_index, []))
        try:
            with st.spinner("The AI station master is preparing a grounded hint..."):
                hint, usage = request_hint_live(api_key, hint_index, previous)
            st.session_state.hints.setdefault(hint_index, []).append(hint)
            st.session_state.hint_requests += 1
            st.session_state.token_total += usage["total_tokens"]
            st.rerun()
        except Exception as exc:
            st.error(friendly_error(exc), icon=":material/error:")

    if st.session_state.hints:
        with st.expander("Hint conversation", expanded=True, icon=":material/chat:"):
            for index, hints in st.session_state.hints.items():
                st.markdown(f"**Puzzle {index + 1} — {PUZZLES[index].station}**")
                for number, hint in enumerate(hints, 1):
                    st.write(f"Hint {number}: {hint}")

    with st.form("puzzle_answers", border=False):
        answer_values: list[str] = []
        for index, (puzzle, generated) in enumerate(zip(PUZZLES, journey["puzzles"])):
            with st.container(border=True):
                st.caption(f"Station {index + 1} of 5 · {puzzle.station}")
                st.subheader(puzzle.title)
                st.write(generated["narrative"])
                st.markdown(f"**{puzzle.question}**")
                answer_values.append(
                    st.text_input(
                        f"Your answer for puzzle {index + 1}",
                        placeholder="Type your answer",
                        key=f"answer_{index}",
                    )
                )
        submitted = st.form_submit_button(
            "Submit all five answers", type="primary", icon=":material/check_circle:", width="stretch"
        )

    if submitted:
        if any(not answer.strip() for answer in answer_values):
            st.warning("Please answer all five puzzles before submitting.", icon=":material/warning:")
        else:
            results = evaluate_all(answer_values)
            score = score_results(results)
            st.session_state.answers = answer_values
            st.session_state.results = results
            st.session_state.score = score
            missed = [index + 1 for index, correct in enumerate(results) if not correct]
            try:
                with st.spinner("Generating personalized completion feedback..."):
                    feedback, usage = completion_feedback_live(api_key, player_name, score, missed)
                st.session_state.feedback = feedback
                st.session_state.token_total += usage["total_tokens"]
            except Exception as exc:
                st.session_state.error = friendly_error(exc)
            st.session_state.submitted = True
            st.rerun()
else:
    elapsed = max(1, int(time.time() - st.session_state.started_at))
    correct_count = sum(st.session_state.results)
    success_rate = correct_count / len(PUZZLES) * 100
    st.html(
        f'<div class="score"><h2>{st.session_state.score} / 50</h2>'
        f'<p>{correct_count} correct · {success_rate:.0f}% success rate · {elapsed // 60}m {elapsed % 60}s</p></div>'
    )
    if st.session_state.feedback:
        st.info(st.session_state.feedback, icon=":material/psychology:")
    if st.session_state.error:
        st.error(st.session_state.error, icon=":material/error:")

    st.subheader("Answer review")
    for index, (puzzle, selected, correct) in enumerate(
        zip(PUZZLES, st.session_state.answers, st.session_state.results)
    ):
        with st.container(border=True):
            st.markdown(f"**Puzzle {index + 1}: {puzzle.title}**")
            st.write(puzzle.question)
            st.write(f"Your answer: **{selected}**")
            if correct:
                st.success("Correct — 10 points", icon=":material/check_circle:")
            else:
                st.error("Incorrect — 0 points", icon=":material/cancel:")
                st.markdown(f"**Correct answer: {puzzle.answers[0]}**")
                st.caption(puzzle.explanation)

    st.subheader("Evaluation metrics")
    metric_row = st.container(horizontal=True)
    metric_row.metric("Success rate", f"{success_rate:.0f}%")
    metric_row.metric("Hints used", st.session_state.hint_requests)
    metric_row.metric("Completion time", f"{elapsed}s")
    metric_row.metric("Prompt tokens", st.session_state.token_total)
    coherence = st.slider("Rate dialogue coherence", 1, 5, 4)
    st.caption(f"Player coherence rating: {coherence}/5. Use this feedback to refine future prompts.")
    st.button("Play another generated journey", on_click=reset_game, type="primary", icon=":material/replay:")
