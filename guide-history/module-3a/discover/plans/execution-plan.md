# Module 3a Execution Plan

## Files that change
| File | Change |
|---|---|
| `finnacle_mcp_server/server.py` | Add `get_my_expense_claims` tool below the marked comment |

No other file changes. `mcp_runtime.py`, `tests/test_module3a.py`, `pyproject.toml`, and all
data files are untouched.

## Steps, in order

1. **Add a Pydantic input model with no fields** (`GetMyExpenseClaimsInput`).
   This is what forces the MCP framework to publish an empty input schema to the model.

2. **Add the `get_my_expense_claims` tool function** with:
   - `ctx: Context` as its only parameter (no other parameters, so the model sees nothing)
   - reads `asker_id` via `getattr(ctx.request_context.meta, "asker_id", None)`
   - raises `ValueError` with the word "asker" if `asker_id` is `None`
   - reads `data/expense_claims.csv` with `csv.DictReader`
   - filters rows where `employee_id == asker_id`
   - sorts filtered rows by `expense_date` descending
   - builds output dicts with the eight required fields; `amount` cast to `int`
   - returns `json.dumps(result, ensure_ascii=False)`
   - logs with `logger.info`, never `print`

3. **Write the tool's docstring** describing: no input, what it returns, all eight fields with
   their formats (dates YYYY-MM-DD, amount in rupees as an integer).

## Tests to run
- `uv run pytest tests/test_module3a.py` — all six locked tests must pass
- `uv run tools_check.py --as E017` — must list EXP-0033 only
- `uv run tools_check.py --as E012` — must list EXP-0031 and EXP-0027 only
- `uv run check.py` — every line PASS

## What I will not do
- No changes to `mcp_runtime.py`, `handler.py`, `main.py`, or any test file
- No new dependency, no pyproject.toml change
- No chat-page route test (the prompt says this tool can't be reached through the chat page yet)
