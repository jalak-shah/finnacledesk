# Code generation plan — Module 1: the Gemini call

One file changes: `gemini_client.py`. Only the body of `call_gemini()` is written; everything
above it stays exactly as given.

---

## Steps

- [x] **Step 1 — Record start time**
  At the top of `call_gemini()`, call `time.time()` and store the result. This is the reference
  point for `duration`. It goes before any network activity so the duration includes all retries.

- [x] **Step 2 — Define the inner function that calls Gemini**
  Write a nested function (e.g. `_call()`) that does exactly one thing: creates the client and
  calls `generate_content`. Use the exact call shape from the rules:
  ```python
  client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
  return client.models.generate_content(
      model=MODEL_NAME,
      contents=message_text,
      config=types.GenerateContentConfig(system_instruction=system_instruction),
  )
  ```
  Keeping this in its own function makes it easy to wrap with the retry decorator in the next step.

- [x] **Step 3 — Decorate the inner function with tenacity retry**
  Apply `@retry` to `_call` using the settings from the rules:
  ```python
  stop=stop_after_attempt(3)
  wait=wait_exponential(multiplier=1, min=1, max=4)
  ```
  Do not set `reraise=True` here — instead catch tenacity's own `RetryError` in the next step and
  convert it to a `GeminiAPIError`. That way the error type the desk sees is always `GeminiAPIError`,
  which `handler.py` already knows how to handle.

- [x] **Step 4 — Call the inner function; convert RetryError to GeminiAPIError**
  Call `_call()` inside a `try/except`. Import `RetryError` from `tenacity` and catch it:
  ```python
  from tenacity import RetryError
  except RetryError as exc:
      raise GeminiAPIError("Gemini did not respond after 3 attempts.") from exc
  ```
  This is the only place `GeminiAPIError` is raised.

- [x] **Step 5 — Extract reply text**
  Read `response.text`. Use `getattr(response, "text", "") or ""` to safely return `""` when the
  field is missing or falsy — no log, no error, as decided in Q1.

- [x] **Step 6 — Read token counts from usage_metadata**
  Build the `usage_metadata` dict by reading the three fields from `response.usage_metadata`:
  ```python
  {
      "input_tokens":  response.usage_metadata.prompt_token_count,
      "output_tokens": response.usage_metadata.candidates_token_count,
      "total_tokens":  response.usage_metadata.total_token_count,
  }
  ```
  These are the exact field names the `FakeClient` in the test sets, and the exact key names
  `handler.py` reads.

- [x] **Step 7 — Compute duration and return**
  ```python
  duration = time.time() - start
  return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}
  ```

---

## Checklist against module-1.md (Code generation plan section)

- The call uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))` — Step 2.
- Retry allows 3 attempts in all, with growing wait — Step 3.
- The given `@traceable` line above `call_gemini()` stays as it is — it is above the function signature; the body below it does not affect it.
