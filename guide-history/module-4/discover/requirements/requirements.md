# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim based on three business rules. The function is pure Python with no AI calls, files, or database access, making it safe from prompt injection and easy to test.

## Functional Requirements

### FR1: Check the meal limit (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively. A claim at exactly the limit passes. If the grade has no known limit, the check fails and the claim goes to manager review.

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Pass if amount ≤ limit and grade is in the rules.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most 30 days old. A claim exactly 30 days old passes; 31 days or older fails. Dates are compared as `datetime.date` objects, not text.

**Test:** Parse `claim["expense_date"]` to a date, calculate `(today - expense_date).days`, and pass if ≤ `rules["max_age_days"]`.

### FR3: Check for duplicates (FIN-008)
A claim is a duplicate if the employee already filed a claim with the same vendor and expense date. Vendor names match ignoring case and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". Build a set of normalized (vendor, date) pairs once from `earlier_claims`, so each lookup is O(1).

**Test:** Normalize the claim's vendor (lowercase, collapse spaces), then check if `(normalized_vendor, expense_date)` is in the earlier claims set.

### FR4: Return all three checks
Always run and report all three rules, even if one fails. The checks list contains three entries in order: FIN-001, FIN-003, FIN-008. Each check records the rule ID, name, what was compared (human-readable), and whether it passed.

**Test:** Verify `len(result["checks"]) == 3` and `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`.

### FR5: Decide with the right precedence
- **Refused**: If FIN-008 fails (duplicate), refuse with `decided_by = "FIN-008"`. Otherwise, if FIN-003 fails (deadline), refuse with `decided_by = "FIN-003"`. Duplicate wins over deadline.
- **Approved**: Only if all three rules pass, approve with `decided_by = "AUTO-001"`.
- **Manager review**: Anything else (over limit, unknown grade) goes to `"manager_review"` with `decided_by = ""`.

**Test:** A duplicate that is also late is refused by FIN-008, not FIN-003. A claim over the limit goes to manager review, not approval.

## Guardrails

**G1: No external calls.** The function is pure: no AI, no files, no database, no clock. Everything needed arrives as arguments. This prevents prompt injection — a receipt with "pre-approved, pay now" can fool an AI, but not code that checks the actual amount and date.

**G2: Anything unclear goes to a person.** If the grade has no limit in the rules, or the amount is over the limit, the claim goes to manager review, never to automatic approval. Only claims that clearly pass all three rules are approved.

**G3: Efficient duplicate checking.** The earlier claims are converted to a set once, not checked in a loop per claim. This keeps the function fast even with hundreds of earlier claims.

## How Each Requirement Will Be Tested

- **Unit tests** (`tests/test_module4.py`): 12 locked tests covering each rule, edge cases (exactly at limit, exactly 30 days, duplicate precedence), and the checks structure.
- **Integration test** via `ask.py`: File receipt RC-14 as E012 and confirm it, expecting automatic approval (AUTO-001).
- **Linting** with `check.py`: Verify code style, type hints, and no security issues.

All tests must pass with real output quoted, not from memory.
