# Requirement verification questions — Module 1

These questions are about the small gaps in the spec that would change what I build. Everything the rules
pin down exactly (the API call shape, the tenacity settings, the return dict keys) is already clear and
listed as an assumption below.

---

## Q1 — What should `call_gemini()` return when Gemini sends back a response with no text?

The docstring says `reply` should be `""` if there is no text. That matches the test file (no test
covers this case, so either way the tests pass). My question is: should I log a warning so you can spot
it in the terminal?

- **A** — Return `""` silently (no log line). ← *my recommendation; keeps the function simple*
- **B** — Return `""` and log a warning via `logger.warning(...)`.
- **C** — Raise `GeminiAPIError` so the user gets the friendly-error reply instead of a blank box.
- **D** — Other (please describe).

[Answer]: A — Return `""` silently.

---

## Q2 — Should the retry log anything when a call fails and is about to try again?

Tenacity can log retries automatically, or we can add our own `logger.warning(...)` before each retry so
you see "attempt 2 of 3" in the terminal. The tests don't check for log output either way.

- **A** — Log nothing extra; the existing `logging.INFO` level is enough. ← *my recommendation; less noise*
- **B** — Log a `WARNING` for every failed attempt before retrying.
- **C** — Other (please describe).

[Answer]: A — No extra logging. `@traceable` already traces each call; nothing logs the key or settings.

---

## Assumptions I am making (no answer needed — just read and tell me if anything is wrong)

1. **Retry scope:** The `@retry` decorator wraps only the `generate_content` call, not the whole function
   including the client creation, because creating the client does not fail in the tests or in practice.
2. **Duration measurement:** `duration` is wall-clock seconds from just before the first attempt to just
   after the final successful response (or the last failed attempt). It includes any retry waits.
3. **`pyproject.toml` versions:** The rules say not to change them. I'll check PyPI only if a dependency
   fails to install — I won't change versions pre-emptively.
4. **Only `gemini_client.py` changes:** No other given file is touched.
5. **`MODEL_NAME`:** I use the value already in the file (`"gemini-3.5-flash-lite"`); I don't change it
   even if the model name looks unusual, because the rules say to follow the module prompt exactly.
