# Module 5: Execution plan

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: compute HMAC-SHA256 and return as 64 hex characters
- `make_token()`: build the four-part token string with signature
- `check_token()`: parse and validate token format, signature, and expiry
- `record_decision()`: execute the guarded UPDATE and return whether it changed a row

**Order:** Implement in sequence (sign → make_token → check_token → record_decision) since each builds on concepts from the previous one.

## Tests to run

1. **Module 5 unit tests:** `uv run pytest tests/test_module5.py` — tests all four functions with known inputs
2. **All tests:** `uv run pytest` — ensures earlier modules still pass
3. **Terminal list command:** `uv run approvals.py list` — shows waiting claims with signed links
4. **Terminal decide command:** `uv run approvals.py decide "<link>"` twice — first prints "recorded", second prints "already recorded"
5. **Code quality:** `uv run check.py` — formatting and type checking

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all given and locked)
- No new web routes or pages (approval pages already exist)
- No changes to database schema (the claims table already has status and decided_by columns)
- No logging or error messages (functions are silent; callers handle output)
- No additional validation beyond what the requirements specify (e.g., no check that claim_id exists in database; that's approvals.py's job)

