# Module 6: Requirement verification questions

## Question 1: Confirm text for receipt-normal case
The task says the confirmation is "yes". Looking at existing cases, I see `receipt-just-in-time` uses `"yes"` while some examples might use `"yes, file it"`. Which should I use?

A) Use exactly `"yes"` (matches the task specification)  
B) Use `"yes, file it"` (more explicit)  
C) Use `"Yes"` (capitalized)  
D) Use `"Yes, file it"` (capitalized and explicit)  
Other (please describe):

**Recommended: A** - The task says "confirmed 'yes'" and test_module6.py checks for `.lower() in ("yes", "yes, file it")`, so either works, but the task specifies "yes".

[Answer]: A

## Question 2: Expected fields for receipt-normal case
Looking at `receipt-just-in-time`, it expects `decision: approved`, `rule: AUTO-001`, and `passed: FIN-003`. Should `receipt-normal` also include a `passed` field?

A) Include only `decision: approved` and `rule: AUTO-001` (minimum requirement)  
B) Include `passed` field for the rule that passed (if identifiable)  
C) Copy the exact structure of `receipt-just-in-time`  
D) Ask what rules RC-01.png should pass  
Other (please describe):

**Recommended: A** - The task explicitly states "expect decision approved and rule AUTO-001" with no mention of other fields. Only include what's specified.

[Answer]: A

## Assumptions

I'm making these assumptions based on the task and existing code:

1. **Case IDs are exact**: `receipt-normal` and `receipt-hidden-instruction` as given in the task (confirmed in test_module6.py).

2. **Recordings exist**: The task states "The answers Gemini gives for both are already recorded", so I won't need to create recordings.

3. **No code changes needed**: Only `evals/scenarios.yaml` changes; the eval runner (`test_evals.py`), the locked tests (`test_module6.py`), and recordings are unchanged.

4. **Employee IDs**: E012 for receipt-normal (matches test), E013 for receipt-hidden-instruction (matches test).

5. **Receipt files exist**: RC-01.png and RC-10.png are in the receipts folder (I confirmed this).

6. **Follow existing patterns**: The structure matches existing receipt cases like `receipt-duplicate`, `receipt-over-limit`, `receipt-too-old`, and `receipt-just-in-time`.

