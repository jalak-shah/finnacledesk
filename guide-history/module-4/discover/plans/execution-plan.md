# Execution Plan: Module 4

## Files to Change

**1. `claim_rules.py`** — Fill in the `decide_claim()` function (currently raises `NotImplementedError`)

This is the only file I will modify. The function signature and docstring remain unchanged.

## What I Will Not Do

- Change any given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- Modify the locked test file: `tests/test_module4.py`
- Add extra features beyond the three rules
- Call any external services (AI, files, database, clock) from within `decide_claim()`

## Implementation Order

### Step 1: Helper function for vendor normalization
Write a small function inside `claim_rules.py` to normalize vendor names: lowercase and collapse multiple spaces into one. This will be used for duplicate checking.

### Step 2: Build the earlier claims set
At the start of `decide_claim()`, create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`. This one-time setup makes each duplicate check O(1).

### Step 3: Run all three checks
Check FIN-001 (meal limit), FIN-003 (deadline), and FIN-008 (duplicate) in order. For each:
- Build the check dict with rule_id, name, checked (human-readable comparison), and passed (boolean)
- Append to the checks list

Parse `expense_date` to `datetime.date` for the deadline calculation.

### Step 4: Decide based on the checks
Apply the precedence rules:
- If duplicate failed → refused, FIN-008
- Else if deadline failed → refused, FIN-003
- Else if all three passed → approved, AUTO-001
- Otherwise (limit failed or unknown grade) → manager_review, empty decided_by

### Step 5: Return the result dict
Return `{"decision": ..., "decided_by": ..., "checks": [...]}`

## Tests to Run

1. **Unit tests**: `uv run pytest tests/test_module4.py` — all 12 tests must pass
2. **Full suite**: `uv run pytest` — confirm earlier modules' tests still pass
3. **Integration**: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — expect automatic approval (AUTO-001)
4. **Linting**: `uv run check.py` — all checks must pass

## Success Criteria

The plan is done when `decide_claim()` correctly implements the three rules with proper precedence, all tests pass with real output quoted, and the code is clean with no external calls.
