"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date, datetime


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase and collapse multiple spaces into one."""
    return " ".join(vendor.lower().split())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build set of earlier claims for duplicate checking
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Parse claim data
    amount = float(claim["amount"])
    grade = claim["grade"]
    vendor = claim["vendor"]
    expense_date_str = claim["expense_date"]
    expense_date = datetime.strptime(expense_date_str, "%Y-%m-%d").date()
    
    checks = []
    
    # FIN-001: Meal limit check
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade {grade!r} has no known limit"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    })
    
    # FIN-003: Deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"{age_days} days old (expense date {expense_date_str}), limit {max_age_days} days"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    })
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(vendor)
    is_duplicate = (normalized_vendor, expense_date_str) in earlier_set
    fin008_checked = f"vendor '{vendor}' on {expense_date_str}"
    if is_duplicate:
        fin008_checked += " (duplicate found)"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": fin008_checked,
        "passed": not is_duplicate
    })
    
    # Determine decision based on precedence
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and not is_duplicate:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
