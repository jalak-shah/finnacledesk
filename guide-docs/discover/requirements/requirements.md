# Requirements — Module 1: the Gemini call

## Goal
Fill `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can ask
Gemini one question and get back its answer with the real token counts, retrying automatically when
Gemini is busy.

---

## Functional requirements

**FR1 — Answer**  
`call_gemini()` sends `message_text` to Gemini using the exact API call specified in the rules, and
returns a dict with three keys:
- `reply`: the response text, or `""` if the response has no text (silent, no log).
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens`, read directly from
  the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`,
  `total_token_count`). These values are never estimated or invented.
- `duration`: wall-clock seconds (float) from before the first attempt to after the successful response,
  including any retry waits.

**FR2 — Retry**  
If `generate_content` raises any exception, the call is retried. At most 3 attempts are made in total.
The wait between attempts grows: starting at 1 second, doubling each time, capped at 4 seconds
(tenacity `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`). If all 3 attempts
fail, `GeminiAPIError` is raised with a short message. No extra log lines are written for retries.

**FR3 — API key safety**  
The key is read from `.env` via `os.getenv("GEMINI_API_KEY")` at call time. It is never printed,
logged, or written into any file.

---

## Guardrails (what must never happen, and how the code prevents it)

| Must never happen | How the code prevents it |
|---|---|
| Token counts are estimated or hardcoded | They are read from `response.usage_metadata` only — no arithmetic, no literals |
| The key appears in a file or log | `os.getenv()` is the only access; no f-string or log statement touches it |
| More than 3 Gemini calls per user message | `stop_after_attempt(3)` hard-limits attempts |
| A Gemini failure crashes the desk | `GeminiAPIError` is raised, and `handler.py` (given) catches it and returns a friendly reply |

---

## How each requirement is tested

| Requirement | Test in `test_module1.py` |
|---|---|
| FR1 — correct reply text | `test_it_returns_the_answer` |
| FR1 — real token counts | `test_it_returns_the_real_token_counts` |
| FR1 — correct model and config passed | `test_it_sends_the_question_and_the_instruction` |
| FR1 — duration is a non-negative number | `test_it_reports_how_long_the_call_took` |
| FR2 — one failure then success retries | `test_a_failure_is_retried` |
| FR2 — three failures raise GeminiAPIError after exactly 3 attempts | `test_it_gives_up_after_three_attempts` |
| FR3 — key safety | `git diff --cached` key scan at Finish; key never appears in test output |
