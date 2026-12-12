# Execution plan — Module 1: the Gemini call

## Files that change

| File | What changes |
|---|---|
| `gemini_client.py` | Fill the body of `call_gemini()` — the only change in this module |

No other file is touched. `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`,
`tests/test_module1.py`, and `pyproject.toml` stay exactly as they are.

## Unit of work

One function body, in one file. The steps inside it are:

1. Record the start time with `time.time()`.
2. Define an inner function that calls `genai.Client(...).models.generate_content(...)` with the
   exact arguments the rules specify.
3. Decorate that inner function with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=False)` — but re-raise as `GeminiAPIError` after the final failure.
4. Call the inner function. If it exhausts all attempts, catch tenacity's `RetryError` and raise
   `GeminiAPIError` with a short message.
5. Read `reply` from `response.text` (or `""` if absent).
6. Read token counts from `response.usage_metadata`.
7. Compute `duration` as `time.time() - start`.
8. Return the dict.

## Tests

- `uv run pytest tests/test_module1.py` — all five unit tests must pass; the `live` test is skipped.
- `uv run ask.py "What is FinnacleDesk?" --as E012` — real Gemini call; reply and token counts above zero.
- `uv run check.py` — every line PASS.

## What this plan does not do

- No changes to any other file.
- No new features (history, images, streaming) — those belong to later modules.
