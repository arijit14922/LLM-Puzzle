# Prompt examples

## Journey generation

The system prompt tells the model to create a coherent, family-friendly Indian Railways journey using only supplied puzzle specifications and retrieved context. It explicitly forbids revealing or changing answers and requires structured JSON with one narrative and two progressive hints for every puzzle.

## Adaptive hint

The hint chain receives the fixed puzzle, the most relevant RAG passages, and the number of earlier hints. It must produce one progressively clearer clue without evaluating the player's response or stating the answer.

## Completion feedback

The completion chain receives the player name, deterministic score, and missed question numbers. It can encourage the player but cannot modify scoring.

These constraints separate creative generation from game authority, preventing narrative variation from making a puzzle unsolvable.
