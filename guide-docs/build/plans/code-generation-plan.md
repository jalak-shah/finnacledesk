# Module 3a Code Generation Plan

All changes are in `finnacle_mcp_server/server.py`, appended below the comment
`# Module 3a: add the get_my_expense_claims tool below this line.`

## Steps

- [ ] **Step 1 — Add imports**
  Add `import csv` and `from pathlib import Path` at the top of the file (after the existing
  imports). `json` and `logging` are already imported; no other new imports needed.

- [ ] **Step 2 — Add the empty Pydantic input model**
  ```python
  class GetMyExpenseClaimsInput(BaseModel):
      """No fields: the model has no way to name an employee."""
      model_config = {"extra": "forbid"}
  ```
  `BaseModel` is already imported. `extra = "forbid"` means any argument the model tries to
  pass is rejected outright.

- [ ] **Step 3 — Add the tool function**
  ```python
  @mcp.tool()
  def get_my_expense_claims(ctx: Context) -> str:
  ```
  - No parameters other than `ctx`. The MCP framework sees no inputs.
  - Read asker: `asker_id = asker_id_from(ctx)`
  - Guard: if `asker_id is None` raise `ValueError("No asker_id in request meta — cannot identify who is asking.")`
  - Validate empty input: `GetMyExpenseClaimsInput()` (instantiate with no args; this is the
    Pydantic check that the tool truly accepts no fields)
  - Read CSV: `csv.DictReader` on `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
  - Filter: keep rows where `row["employee_id"] == asker_id`
  - Sort: descending by `row["expense_date"]` (ISO strings sort correctly as plain strings)
  - Build output dicts with exactly these keys: `claim_id`, `employee_id`, `expense_date`,
    `vendor`, `category`, `amount` (cast to `int`), `status`, `submitted_on`
  - Return `json.dumps(result, ensure_ascii=False)`
  - Log with `logger.info("get_my_expense_claims called by %s", asker_id)` — no `print`

- [ ] **Step 4 — Write the docstring**
  Describe: takes no input; returns a JSON array of the caller's expense claims, newest first
  by expense date; each claim has claim_id, employee_id, expense_date (YYYY-MM-DD), vendor,
  category, amount (integer, rupees), status, submitted_on (YYYY-MM-DD).

## Checklist items this plan satisfies

- Asker read with `getattr(ctx.request_context.meta, "asker_id", None)` ✓ (via `asker_id_from`)
- Pydantic model that accepts no fields ✓ (Step 2)
- Tool description states fields, formats, and that it takes no input ✓ (Step 4)
- No `print` anywhere in the server ✓ (Step 3 uses `logger.info`)
- `mcp==1.30.0` unchanged ✓ (no pyproject.toml touch)
