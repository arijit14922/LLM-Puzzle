# RailQuest India project report

## Scope and design

RailQuest India is a five-station text puzzle journey themed around Indian Railways. The player receives model-generated station narratives, can request adaptive hints, submits all five answers together, and receives deterministic scoring out of 50. Incorrect answers show the accepted answer and explanation.

## Model selection

The project uses the open-weight `openai/gpt-oss-20b` model through Groq. LangChain composes prompts, invokes the model, and carries structured outputs into the Streamlit game. This modern GPT-like model fulfills the assignment's open-source/open-weight model category while avoiding dependency on older deprecated GPT-Neo, GPT-J, or Llama 2 hosted endpoints.

## Architecture

`Streamlit UI → LangChain prompt chain → local RAG retrieval → Groq model`

`Submitted answers → deterministic Python validator → score/review → LangChain feedback`

The model controls atmosphere, narrative variation, progressive hints, and personalized feedback. Python controls accepted answers and scoring, ensuring logical consistency.

## Prompt engineering

Journey prompts contain explicit JSON schemas, supplied puzzle IDs, retrieved context, and rules forbidding answer changes or leakage. Hint prompts include the number of hints already requested so explanations become progressively clearer. Feedback prompts treat the Python score as immutable.

## RAG

The local knowledge base contains short passages about signals, platforms, coaches, tickets, trains, and puzzle fairness. A transparent lexical retriever ranks documents by token overlap and injects the two most relevant passages into each prompt. This reduces unsupported claims and makes grounding easy to audit.

## Narrative richness and diversity

Five Indian stations create a connected journey. Puzzle types include a safety rule, railway vocabulary, a number sequence, a travel-document clue, and a riddle. The model varies scenes and hint wording across sessions while fixed solutions preserve fairness.

## Evaluation metrics

The completion screen measures success rate, hints used, completion time, model token usage, and a player-provided 1–5 dialogue-coherence rating. Recommended targets are at least 80% completion, no contradictory scoring, no answer leakage, coherence of at least 4/5, and concise token use.

## Automated evaluation

Tests cover perfect, incorrect, mixed, alternative-answer, incomplete-submission, normalization, scoring, and RAG-relevance paths. Human sessions should additionally assess narrative coherence, hint usefulness, difficulty, and engagement.

## Technical challenges and refinements

LLMs may return malformed structures, leak solutions, or invent facts. The implementation validates generated JSON, does not send accepted answers to the journey generator, grounds prompts through RAG, and keeps answer authority outside the model. API authentication, quota, and rate-limit errors are surfaced without a demo fallback.

## Future work

Potential improvements include a vector embedding retriever, persistent anonymized evaluation data, more puzzle packs, automated answer-leakage checks, and difficulty adaptation based on prior attempts.
