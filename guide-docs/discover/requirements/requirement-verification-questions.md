# Module 5: Requirement verification questions

## Question 1: Token validation strictness
When checking a token's claim ID format in `check_token()`, how strict should the validation be?

A. Check only that it matches the pattern `EXP-\d+` (e.g., EXP-0035)  
B. Check the pattern and that the number part is positive  
C. Only check that the claim_id is not empty; let the database reject invalid IDs  
D. Other (please describe)

**Recommended: A** — The tests show tokens like "EXP-0035", and the docstring says "claim IDs look like EXP-0035". Pattern matching is enough; the database will reject IDs that don't exist.

[Answer]: A

---

## Question 2: Signature comparison edge case
When comparing signatures with `hmac.compare_digest()`, what should happen if the provided token has a signature that's not exactly 64 hex characters?

A. Return "invalid" immediately without calling `compare_digest` (since it expects equal-length inputs)  
B. Pad or truncate to 64 characters, then compare  
C. Let `compare_digest` handle the length mismatch  
D. Other (please describe)

**Recommended: A** — The docstring says the signature must be "64 hex characters", so a token with the wrong length is invalid by definition. Checking the format before comparison is clearer and safer.

[Answer]: A

---

## Question 3: Expiry boundary behavior
The docstring says "expired" means "now is at or after the expiry". Should the comparison be:

A. `now >= expires_at` (at or after means expired)  
B. `now > expires_at` (only after means expired)  
C. Other (please describe)

**Recommended: A** — "At or after" means >= in plain English, and the test shows `check_token(make_token(..., NOW), KEY, NOW)[0] == "expired"`, confirming that a token expires at the exact timestamp.

[Answer]:  A

---

## Question 4: Database error handling in record_decision()
If the UPDATE in `record_decision()` raises a database error (e.g., foreign key violation, locked database), should the function:

A. Let the exception propagate; `approvals.py` owns the transaction and will handle it  
B. Catch the exception and return False  
C. Catch, log, and re-raise  
D. Other (please describe)

**Recommended: A** — The docstring says "approvals.py runs this inside its own transaction", and `approvals.py` has a try/except around the call with ROLLBACK. Let the caller handle errors.

[Answer]: A

---

## Assumptions

1. **Token parts separator:** The token format uses dots (`.`) as shown in the docstring: `claim_id.decision.expires_at.signature`.

2. **Decision values:** The only valid decision values are "approve" and "reject" (lowercase), as shown in the tests and in `approvals.py`'s `DECISIONS` dict.

3. **Signature encoding:** The signature is lowercase hexadecimal (64 characters), as shown in the test `test_the_signature_is_hmac_sha256_in_hex()`.

4. **Status values in database:** The claim status is exactly "manager_review" when waiting for decision (the WHERE clause will check this exact string).

5. **New status values:** When recording a decision, `new_status` will be "approved" or "rejected" (past tense), as shown in `approvals.py`'s `DECISIONS = {"approve": "approved", "reject": "rejected"}`.

6. **No empty tokens:** `check_token()` can receive empty or malformed strings; it should return `("invalid", "", "")` for these.

