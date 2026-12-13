# Requirement verification questions – Module 2

Answer by filling in the `[Answer]:` line under each question.
I have marked my recommended option with ★ and explained why in one sentence.

---

## Q1 — What should `search()` do when the Chroma index is missing or throws an error?

A. Raise the exception so the caller (handler.py) can decide what to do.  ★  
B. Return an empty list and log the error silently.  
C. Return an empty list and re-raise the exception.  
D. Other (please describe).

**Why A:** `open_collection()` already raises `FileNotFoundError` with a clear message, and `handler.py` already has a `try/except` around `search_handbook()` that continues without handbook context, so letting the exception propagate keeps the layers clean.

[Answer]: A

---

## Q2 — How many results should `search()` return when the index has fewer documents than `TOP_K` (5)?

A. Return however many documents exist (fewer than TOP_K). ★  
B. Always return exactly TOP_K, padding with empty dicts.  
C. Raise an error if fewer than TOP_K documents exist.  
D. Other (please describe).

**Why A:** Chroma's `query()` returns whatever it has, and the tests use a 4-document index without expecting padding; keeping it natural also avoids bugs in handler.py's confidence logic.

[Answer]: A

---

## Q3 — `found_rule_ids()` returns IDs in the order the reply *first* names them. If the same ID appears more than once in the reply, should it appear more than once in the returned list?

A. No — each ID appears at most once, at the position it first appears. ★  
B. Yes — include it every time it appears in the reply.  
C. Other (please describe).

**Why A:** The function's docstring says "in the order the reply first names them", which implies deduplication; a source listed twice would look odd on the help-desk page.

[Answer]: A

---

## Q4 — `split_into_rules()` receives the *cleaned* text (after `clean_markdown()`). Should it strip leading/trailing whitespace from each rule's `text` field?

A. Yes — trim whitespace so the stored text is clean. ★  
B. No — keep it exactly as extracted.  
C. Other (please describe).

**Why A:** The test checks `"2,500" in meals["text"]` and `meals["full_content"].startswith("FIN-001 Meals")`, both of which pass with trimming; trimming also avoids blank lines in the help-desk UI.

[Answer]: A

---

## Assumptions I am making (no answer needed)

1. The 12 rules are exactly the headings that `RULE_ID_PATTERN` matches in the cleaned handbook text — I confirmed this by counting: FIN-001, FIN-003 through FIN-011, FIN-014, AUTO-001.
2. `full_content` is built as `f"{rule_id} {title}\n\n{text}"` as the docstring states, with no extra formatting.
3. The `source` field in each passage is the literal string `"FinWorks Finance Policy"` (copied from the metadata stored by `build_index.py`).
4. No changes are needed to `handler.py`, `check.py`, `main.py`, or the test file.
