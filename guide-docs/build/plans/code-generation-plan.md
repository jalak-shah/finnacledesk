# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()` to lowercase and collapse multiple spaces
- [x] **Step 2:** In `decide_claim()`, build the earlier claims set from `earlier_claims` using normalized vendors
- [x] **Step 3:** Implement FIN-001 check (meal limit) — look up grade in `rules["meal_limit"]`, compare amount, build check dict
- [x] **Step 4:** Implement FIN-003 check (deadline) — parse `expense_date` to date, calculate age in days, compare to `rules["max_age_days"]`, build check dict
- [x] **Step 5:** Implement FIN-008 check (duplicate) — normalize claim vendor, check if `(vendor, date)` in earlier set, build check dict
- [x] **Step 6:** Determine decision and decided_by based on which checks passed, following precedence rules (duplicate > deadline > all pass > manager review)
- [x] **Step 7:** Return the result dict with decision, decided_by, and checks list
- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all tests pass
- [x] **Step 9:** Run `uv run pytest` to confirm earlier modules still pass
- [x] **Step 10:** Run integration test with RC-14 receipt and verify automatic approval
- [x] **Step 11:** Run `uv run check.py` and verify all checks pass
