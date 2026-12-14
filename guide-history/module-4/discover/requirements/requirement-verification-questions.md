# Requirements Verification Questions: Module 4

Before I write the requirements, I need to clarify a few decisions about edge cases and behavior.

---

## Question 1: What happens when the amount equals the meal limit exactly?

According to the docstring: "amount at or under the limit for the employee's grade passes."

**Options:**
- A) **Equal to the limit passes** (recommended: the docstring says "at or under", and test_exactly_at_the_meal_limit_passes confirms this)
- B) Equal to the limit needs manager review
- C) Other (please describe)

**Why I recommend A:** The docstring explicitly says "at or under" and there's a test for this case expecting approval.

[Answer]: A

---

## Question 2: When a claim fails multiple rules, which rule ID goes in decided_by?

The docstring says check in order: FIN-001, FIN-003, FIN-008. If a claim is both past the deadline AND a duplicate, which rule wins?

**Options:**
- A) The first failed rule (FIN-003 for late, before checking duplicates)
- B) **The duplicate rule (FIN-008) wins over other refusals** (recommended: test_a_duplicate_wins_over_the_deadline shows duplicate beats deadline)
- C) Both rules are reported
- D) Other (please describe)

**Why I recommend B:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that a claim that is both duplicate and late is refused with FIN-008, not FIN-003.

[Answer]: B

---

## Question 3: What if the grade is in the claim but not in the meal_limit rules?

For example, grade "4" or "manager" appears in the claim, but only grades 1, 2, 3 have limits in the rules dict.

**Options:**
- A) **Send to manager review** (recommended: "anything not clearly fine goes to manager_review, never to approved", and test_no_known_limit_for_the_grade_goes_to_the_manager confirms this)
- B) Refuse the claim
- C) Use a default limit
- D) Other (please describe)

**Why I recommend A:** The docstring says "anything not clearly fine goes to a person, never to approval" and there's a test for this.

[Answer]: A

---

## Question 4: How should vendor name matching work for duplicates?

The docstring says "Vendors match ignoring capitals and extra spaces". What exactly should we normalize?

**Options:**
- A) **Lowercase and collapse multiple spaces into one, strip leading/trailing spaces** (recommended: test shows "Cafe  Aroma " matches "CAFE AROMA")
- B) Only lowercase, leave spaces as-is
- C) Remove all spaces
- D) Other (please describe)

**Why I recommend A:** The test `test_a_duplicate_is_refused_by_fin_008` checks that "Cafe  Aroma " (with trailing space and double space) matches "CAFE AROMA" (uppercase), so we need both case-insensitive and space normalization.

[Answer]: A

---

## Question 5: Should the checks list always contain all three rules?

Even if a claim is refused by FIN-008 (duplicate), should the checks list still include FIN-001 and FIN-003?

**Options:**
- A) **Yes, always check all three rules and report all results** (recommended: test_a_claim_that_passes_all_three_rules_is_approved checks for all three rule IDs, and other tests also expect all checks)
- B) Stop at the first failure
- C) Other (please describe)

**Why I recommend A:** The first test checks that all three rule IDs appear in the checks list: `assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`

[Answer]: A

---

## Question 6: What goes in the "checked" field for each check?

The test says `assert check["checked"] and isinstance(check["passed"], bool)` — it must be truthy and there must be a passed boolean.

**Options:**
- A) A short description of what was compared (e.g., "₹2600 against limit ₹2500 for grade 3")
- B) The actual values compared (e.g., "2600 vs 2500")
- C) **A human-readable statement of the comparison** (recommended: makes debugging easier and matches the test requirement)
- D) Other (please describe)

**Why I recommend C:** The checked field should help someone understand what was verified, making it easier to debug failed claims.

[Answer]: C

---

## Assumptions I'm making:

1. **Date parsing**: The expense_date comes as a string "YYYY-MM-DD" and I'll parse it to datetime.date for comparison
2. **Earlier claims structure**: Each dict in earlier_claims has at least "vendor" and "expense_date" keys
3. **Rule precedence**: When refused, duplicate (FIN-008) takes precedence over deadline (FIN-003), which takes precedence over limit (FIN-001)
4. **Empty vendor**: An empty or whitespace-only vendor is treated as-is (not normalized to something else)
5. **Performance**: The set-based duplicate check is built once at the start, not per check

Please review these questions and assumptions. I'll write the requirements once you answer.
