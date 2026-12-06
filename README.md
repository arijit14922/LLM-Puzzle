# RailQuest India — LLM text puzzle game

RailQuest India fully implements the capstone's text-puzzle workflow with an open-weight GPT-like model, LangChain orchestration, retrieval-augmented generation, Streamlit UI, multi-turn adaptive hints, deterministic game state, evaluation metrics, documentation, and automated path tests.

## Setup

```powershell
python -m pip install -r requirements.txt
python run_app.py
```

On Windows, `run_app.py` selects a selector-based event loop before Streamlit starts, preventing harmless Python 3.14 Proactor cleanup errors such as `WinError 10054`. The standard `python -m streamlit run main.py` command also works, but may print that callback traceback when a browser connection closes. Python 3.12 is recommended for the most mature third-party library compatibility.

Open `http://localhost:8501`. Create a Groq key at https://console.groq.com/keys and enter it in the sidebar. You can also set the `GROQ_API_KEY` environment variable or create `.streamlit/secrets.toml` locally:

```toml
GROQ_API_KEY = "gsk_your_key_here"
```

The app requires a live Groq connection. It displays a user-facing message if a provider request fails.

## Deploy from GitHub

1. Upload the project to a GitHub repository. Keep `main.py`, `requirements.txt`, the Python modules, the JSON files, and `.streamlit/config.toml` at their current paths. Exclude `API.txt`, `.env`, and `.streamlit/secrets.toml`, including when uploading through the GitHub web interface.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), select **Create app**, choose the GitHub repository and branch, and set the main file path to `main.py`.
3. In **Advanced settings**, select Python 3.12. To supply a shared Groq key, paste the TOML above with your key into **Secrets**. With no shared key, players can enter their own key in the sidebar.
4. Select **Deploy** and add the resulting `streamlit.app` URL to the GitHub repository's **Website** field.

GitHub Pages serves static files. The interactive game runs at the Streamlit URL. [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)

## Gameplay

1. Generate a new five-station journey.
2. Read the LLM-generated scenes and fixed solvable questions.
3. Ask the AI hint desk for progressively clearer RAG-grounded hints if needed.
4. Enter all five answers. Nothing is evaluated while typing.
5. Submit all answers together.
6. Receive 10 points per correct solution, up to 50 points.
7. Review correct answers beneath mistakes and inspect evaluation metrics.

## Architecture

- `main.py` — Streamlit interface, multi-turn session state, metrics, deferred submission
- `game_engine.py` — immutable puzzles, answer normalization, evaluation, scoring
- `llm_service.py` — LangChain Groq chains for journeys, hints, and feedback
- `rag.py` — transparent local retrieval logic
- `railway_knowledge.json` — grounding knowledge base
- `model_config.json` — auditable model configuration
- `test_game.py` — automated gameplay and RAG paths
- `REPORT.md` — design, analysis, metrics, and technical challenges
- `PRESENTATION.md` — slide-by-slide demo presentation outline
- `prompts.md` — representative prompt designs
- `sample_interaction.md` — documented interaction example

## Model and safeguards

`openai/gpt-oss-20b` is invoked on Groq through LangChain. Journey generation never receives accepted answers. Structured output is validated for all five puzzle IDs and two hints per puzzle. RAG context limits unsupported narration. The Python engine alone decides correctness and score.

## Testing

```powershell
python -m pytest -q
```

Tests cover perfect, mixed, wrong, alternative-answer, incomplete, normalization, scoring, and retrieval paths. For human evaluation, record success rate, hints, time, prompt tokens, dialogue coherence, narrative engagement, and any contradiction or leakage.

## Colab

Upload the entire project, install `requirements.txt`, run Streamlit on port 8501, and expose it using ngrok. Keep API keys out of shared notebooks and repositories.

## Troubleshooting

- **401/authentication:** check the Groq key.
- **402:** check Groq account or project limits; the app does not enter demo mode.
- **429:** wait briefly or inspect account rate limits.
- **Invalid journey structure:** retry generation; output validation rejected malformed model JSON.
- **Missing module:** rerun `python -m pip install -r requirements.txt`.
