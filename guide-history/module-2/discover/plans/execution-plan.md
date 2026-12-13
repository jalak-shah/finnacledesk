# Execution plan – Module 2: RAG over the handbook

## Files that change

| File | What changes |
|---|---|
| `build_index.py` | Fill `split_into_rules()` — replace the `raise NotImplementedError` |
| `handbook_search.py` | Fill `search()` and `found_rule_ids()` — replace both `raise NotImplementedError` stubs |

No other file is touched. `handler.py`, `check.py`, `main.py`, `ui/`, `tests/test_module2.py`, and all given helpers stay exactly as they are.

## Work, in order

### Unit 1 — `split_into_rules()` in `build_index.py`

What it does and why:

The handbook is one long Markdown string. We need to cut it into 12 labelled chunks, one per rule, so each chunk can be embedded and stored separately. The given `RULE_ID_PATTERN` already knows what a rule heading looks like (`### **FIN-001 Meals**`). We use `re.finditer` to get every match and its position, then slice the string between consecutive matches to get each rule's body. Any heading the pattern does not match (the preamble, `## Expense rules`, etc.) is simply never a match start, so it ends up inside the previous rule's body — which is fine because the text between two rule headings is just the rule's own content.

Steps:
1. Run `RULE_ID_PATTERN.finditer(text)` to get all matches in order.
2. For each match, record `rule_id` (group 1), `title` (group 2), and the character position where the heading line ends (`match.end()`).
3. Slice from that position to the start of the next match (or end of string) to get the raw body text.
4. Strip whitespace from the body text.
5. Build the dict: `rule_id`, `title`, `text`, `full_content`.
6. Return the list.

### Unit 2 — `search()` in `handbook_search.py`

What it does and why:

RAG works by turning both the question and every stored passage into vectors (lists of numbers) where similar meanings point in similar directions. Chroma stores the passage vectors; we embed the question with the same model, ask Chroma for the nearest neighbours, and convert the distance it returns into a similarity score.

Cosine distance from Chroma is 0 when two vectors point in exactly the same direction (perfect match) and up to 2 when they point in opposite directions. Subtracting from 1 turns it into a score where 1 = perfect match and 0 = no match. We clamp with `max(0.0, ...)` so a distance slightly above 1 (floating-point noise) never gives a negative score.

Steps:
1. Call `embed_question(question)` to get the question vector.
2. Call `open_collection()` to get the Chroma collection (let any exception propagate).
3. Call `collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`.
4. Chroma returns parallel lists: `results["metadatas"][0]` and `results["distances"][0]`.
5. For each pair, build a passage dict from the metadata fields plus `score = max(0.0, 1.0 - distance)`.
6. Return the list (Chroma already returns them best-first by distance, so best score is first).

### Unit 3 — `found_rule_ids()` in `handbook_search.py`

What it does and why:

Gemini might hallucinate a rule ID like FIN-099 that doesn't exist. We scan the reply for every token that looks like a rule ID, then keep only the ones we actually retrieved. The `RULE_ID` pattern is already compiled at the top of the file. We use `re.finditer` (not `findall`) so we see each match in left-to-right order, which gives us first-occurrence ordering. A `seen` set lets us skip duplicates.

Steps:
1. Build a set of `rule_id` values from `passages` (the retrieved list) for O(1) lookup.
2. Walk `RULE_ID.finditer(reply)` left to right.
3. For each match: if it is in the found set and not already in `seen`, add it to the result list and to `seen`.
4. Return the result list.

## Tests

No new test file is needed for the three functions — the locked test file covers every requirement. If I add an extra test file it will be `tests/test_module2_extra.py` and will not change anything already there.

After writing the code I will run:
- `uv run pytest tests/test_module2.py` (must pass; live test skipped)
- `uv run build_index.py` (must end with "Rules indexed: 12")
- `uv run ask.py "What is my meal limit?" --as E012`
- `uv run ask.py "What does rule FIN-099 say?" --as E012`
- `uv run check.py`

## What I will not do

- I will not change `handler.py`, `check.py`, `main.py`, `ui/`, or any test file.
- I will not add logging, retries, or caching beyond what the stubs already have.
- I will not upgrade or downgrade any dependency.
