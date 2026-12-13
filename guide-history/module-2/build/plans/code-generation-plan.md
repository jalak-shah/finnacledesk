# Code generation plan – Module 2: RAG over the handbook

Each step has a checkbox. I tick it in the same message as I finish it.

---

## Step 1 — Fill `split_into_rules()` in `build_index.py`

- [x] Replace the `raise NotImplementedError` stub with the body below.
- Logic:
  - `matches = list(RULE_ID_PATTERN.finditer(text))`
  - For index `i`, rule body starts at `matches[i].end()` and ends at `matches[i+1].start()` (or `len(text)` for the last rule).
  - `rule_id = matches[i].group(1)`, `title = matches[i].group(2)`
  - `text_body = text[start:end].strip()`
  - `full_content = f"{rule_id} {title}\n\n{text_body}"`
- Expected outcome: returns a list of 12 dicts in handbook order.

---

## Step 2 — Fill `search()` in `handbook_search.py`

- [x] Replace the `raise NotImplementedError` stub with the body below.
- Logic:
  - `vector = embed_question(question)`
  - `collection = open_collection()` — no try/except; let exceptions propagate
  - `results = collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`
  - Zip `results["metadatas"][0]` with `results["distances"][0]`
  - For each pair: build dict from metadata fields (`rule_id`, `title`, `text`, `source`) plus `score = max(0.0, 1.0 - distance)`
  - Return the list (Chroma returns best-first, so order is already correct)
- Expected outcome: list of up to `TOP_K` passage dicts, best score first, all scores in [0, 1].

---

## Step 3 — Fill `found_rule_ids()` in `handbook_search.py`

- [x] Replace the `raise NotImplementedError` stub with the body below.
- Logic:
  - `found = {p["rule_id"] for p in passages}` — set of IDs the search returned
  - Walk `RULE_ID.finditer(reply)` left to right
  - Track `seen = set()`; for each match: if `match.group() in found` and not in `seen`, append to result and add to `seen`
  - Return result list
- Expected outcome: ordered, deduplicated list of only the IDs that were retrieved.

---

## Step 4 — Run the tests and success checks

- [x] `uv run pytest tests/test_module2.py` — all non-live tests pass
- [x] `uv run build_index.py` — ends with "Rules indexed: 12"
- [x] `uv run ask.py "What is my meal limit?" --as E012` — FIN-001 appears in citations
- [x] `uv run ask.py "What does rule FIN-099 say?" --as E012` — FIN-099 does not appear in citations
- [x] `uv run check.py` — every line PASS

---

## What does not change

`handler.py`, `check.py`, `main.py`, `ui/`, `tests/test_module2.py`, `open_collection()`, `embed_question()`, the download logic, and the embedding logic are not touched.
