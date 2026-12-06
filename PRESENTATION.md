# Presentation outline

1. **Background** — LLMs can create adaptive text adventures, but puzzle correctness needs guardrails.
2. **Objective** — Build an engaging Indian Railways journey with dynamic narration and fair, testable puzzles.
3. **Technology** — Streamlit, LangChain, Groq, `gpt-oss-20b`, local RAG, deterministic Python scoring.
4. **Architecture** — UI and state; retrieval and prompt chains; LLM creativity; fixed evaluation engine.
5. **Prompt method** — Structured outputs, answer-separation, retrieved context, progressive hints.
6. **Live demo** — Generate a journey, request a hint, answer five puzzles, submit once, review the 50-point score.
7. **Evaluation** — Success rate, hints, time, tokens, coherence rating, automated path tests.
8. **Insights** — Hybrid LLM/deterministic design provides adaptability without sacrificing solvability.
