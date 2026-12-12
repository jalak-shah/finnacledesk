# Requirements – Module 2: RAG over the handbook

## Goal

The desk answers Finance questions from the company handbook instead of from Gemini's memory. It finds the handbook rules whose meaning is closest to the question, gives them to Gemini as context, and shows as sources only the rules the search actually returned. A rule ID Gemini invents (such as FIN-099) must never appear as a source.

---

## Functional requirements

### FR-1 Split the handbook into rules

`split_into_rules(text)` in `build_index.py` must:

- Find every rule heading that `RULE_ID_PATTERN` matches (e.g. `### **FIN-001 Meals**`).
- Skip any section whose heading does not match `RULE_ID_PATTERN` (e.g. the preamble and section titles like `## Expense rules`).
- Collect the text from the end of a heading line to the start of the next heading (or end of file).
- Strip leading and trailing whitespace from that text.
- Return a list of dicts in handbook order, each with:
  - `rule_id` — the ID from group 1 of the pattern (e.g. `"FIN-001"`)
  - `title` — the title from group 2 (e.g. `"Meals"`)
  - `text` — the stripped body text
  - `full_content` — `f"{rule_id} {title}\n\n{text}"`
- The handbook has 12 rules; the function must return exactly 12.

**Test:** `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text`.

### FR-2 Search the handbook by meaning

`search(question)` in `handbook_search.py` must:

- Embed the question using the given `embed_question()`.
- Query the given `open_collection()` for the `TOP_K` closest passages.
- Return a list of passage dicts, best match first, each with:
  - `rule_id`, `title`, `text`, `source` — copied from the passage's Chroma metadata
  - `score` — `max(0.0, 1.0 - cosine_distance)`, where `cosine_distance` is the distance value Chroma returns
- If the index has fewer than `TOP_K` documents, return however many exist (no padding).
- If `open_collection()` raises an exception (including `FileNotFoundError` when the index is missing), let it propagate unchanged. `search()` must not catch or suppress it; `handler.py` handles it.

**Test:** `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields`.

### FR-3 Filter citations to only found rules

`found_rule_ids(reply, passages)` in `handbook_search.py` must:

- Scan the reply string for all tokens matching `RULE_ID` (e.g. `FIN-001`, `AUTO-001`). Matching is case-sensitive; `fin-001` does not match.
- Keep only the IDs that appear in `passages` (the list the search returned).
- Return them in the order the reply first mentions them, with no duplicates (each ID appears at most once, at its first position).
- Make no AI call; this is plain Python only.

**Test:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source`.

---

## Guardrails (what must never happen)

| What must never happen | How the code enforces it |
|---|---|
| A made-up rule ID (e.g. FIN-099) appears as a source | `found_rule_ids()` checks every ID against the `passages` list before returning it |
| One rule's text includes the next rule's body | `split_into_rules()` ends each rule at the character position where the next heading starts |
| A score outside [0, 1] reaches the UI | `search()` clamps the score with `max(0.0, 1.0 - distance)` |
| A non-rule section (preamble, section heading) becomes a passage | `split_into_rules()` skips every heading that `RULE_ID_PATTERN` does not match |
| The missing-index error is hidden from the user | `search()` never wraps `open_collection()` in a try/except; the `FileNotFoundError` with its "run build_index.py" message reaches the caller |
| A lowercase or partial token (e.g. `fin-001`) is treated as a rule citation | `found_rule_ids()` uses `RULE_ID` as-is; that pattern requires uppercase letters and is applied without `re.IGNORECASE` |

---

## Scope

Only these three functions change. No other file is modified.
