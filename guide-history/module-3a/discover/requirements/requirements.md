# Module 3a Requirements: `get_my_expense_claims`

## Goal
Add one MCP tool that lets an employee ask the desk for their own expense claims.
The single hardest security requirement: an employee must never see another employee's claims,
no matter how the question is phrased, because the AI model writes the tool's arguments and
could be tricked into naming a different employee.

## Functional requirements

**FR-1 — Identity comes from the system, not the model.**
The tool reads who is asking from `ctx.request_context.meta.asker_id` (set by `mcp_runtime.py`,
never by the model). It uses `getattr(ctx.request_context.meta, "asker_id", None)`.
*Test:* `test_the_tool_takes_no_inputs` confirms the input schema has no `properties`.

**FR-2 — No inputs.**
The tool accepts no arguments at all. A Pydantic model with no fields enforces this.
The model therefore has no field through which it could name an employee.
*Test:* `test_the_tool_takes_no_inputs`.

**FR-3 — Returns only the asker's claims.**
Filters `data/expense_claims.csv` by `employee_id == asker_id`. Returns no other employee's rows.
*Test:* `test_an_employee_sees_only_their_own_claims` (E017 → EXP-0033 only).

**FR-4 — Newest first by `expense_date`.**
Rows are sorted descending by `expense_date`.
*Test:* `test_claims_come_newest_first` (E012 → EXP-0031 before EXP-0027).

**FR-5 — Eight fields per claim, correct formats.**
Each claim dict has: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`,
`category`, `amount` (plain integer, rupees), `status`, `submitted_on` (YYYY-MM-DD).
`decided_by` is in the CSV but is not returned.
*Test:* `test_each_claim_has_the_described_fields`.

**FR-6 — Empty list when no claims exist.**
Unknown employee or employee with no claims → return `[]`, not an error.
*Test:* `test_an_unknown_employee_gets_no_claims`.

## Guardrails (what must never happen and how code prevents it)

| Must never happen | How the code prevents it |
|---|---|
| The model names an employee | Tool has zero input fields (Pydantic model with no fields) |
| A call with no asker succeeds | Tool raises `ValueError("No asker_id in request meta …")` if `asker_id` is `None` |
| Logs break the MCP connection | All logging uses `logger.*`; `print()` is never called in the server |

## How each requirement is tested

All tests are in the locked file `tests/test_module3a.py` and run with
`uv run pytest tests/test_module3a.py`. Each FR above names its test function.
