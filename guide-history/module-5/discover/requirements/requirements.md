# Module 5: Requirements

## Goal
Implement four functions in `links.py` to create and validate signed approval links and record manager decisions with "first click wins" semantics. Links carry an HMAC-SHA256 signature that prevents forgery, and concurrent clicks are handled safely with a guarded database UPDATE.

## Functional requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload (UTF-8 encoded) using the given key, as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` checks that the signature matches the expected value and that different payloads or keys produce different signatures.

### FR2: Create a signed token
`make_token(claim_id, decision, expires_at, key)` returns a token in the format `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` over the first three parts joined by dots.

**Test:** `test_a_good_link_works()` checks that the token has the right format (three dots, starts with the claim ID and decision).

### FR3: Validate a token
`check_token(token, key, now)` validates a token's format, signature, and expiry. It returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". For "invalid", claim_id and decision are empty strings.

**Validation rules:**
- The token must have exactly four dot-separated parts
- claim_id matches `EXP-\d+`, decision is "approve" or "reject", expires_at is digits, signature is 64 hex characters
- The signature must match (compared with `hmac.compare_digest`, never `==`)
- If `now >= expires_at`, the outcome is "expired"

**Tests:**
- `test_a_changed_letter_is_refused()` checks that any altered character makes the token invalid
- `test_a_link_signed_with_another_key_is_refused()` checks that the wrong key produces invalid
- `test_a_badly_formed_token_is_refused()` checks malformed tokens return invalid
- `test_an_expired_link_is_refused()` checks that tokens at or after expiry are expired

### FR4: Record a decision with "first click wins"
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to 'manager', but only if the claim's status is currently 'manager_review'. It returns True if this click was first (one row changed), False if the decision was already recorded (zero rows changed). It does not commit; the caller manages the transaction.

**Implementation:** One UPDATE with WHERE clause: `WHERE claim_id = ? AND status = 'manager_review'`. The row count determines the return value.

**Tests:**
- `test_the_first_click_records_the_decision()` checks that the first click updates the status and decided_by
- `test_a_second_click_changes_nothing()` checks that a second click with a different decision returns False and doesn't change the status
- `test_a_claim_that_is_not_waiting_is_never_changed()` checks that claims with other statuses are never updated

## Guardrails

**G1: Signatures must be compared safely**  
Signatures are compared with `hmac.compare_digest()`, never with `==`. This prevents timing attacks where the comparison time reveals how many characters matched. The code enforces this by using `compare_digest` for all signature comparisons.

**G2: Concurrent decisions must be safe**  
The "first click wins" rule is enforced with one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. Two concurrent clicks cannot both succeed because the first one changes the status, causing the second UPDATE to match zero rows. The code enforces this by never reading the status separately and then writing; the WHERE clause is the guard.

**G3: The secret key must never leak**  
The key in `data/approval.key` is never printed, logged, or committed to version control. The code receives the key as a parameter and only uses it for signing and verification, never outputting it.

## How each requirement will be tested

1. **Unit tests:** `uv run pytest tests/test_module5.py` runs the locked tests that call each function directly with known inputs and check outputs.

2. **Integration test:** `uv run approvals.py list` shows a waiting claim with signed links, and `uv run approvals.py decide "<link>"` records the decision once and refuses a second attempt.

3. **All tests:** `uv run pytest` confirms that the new code doesn't break earlier modules.

4. **Code quality:** `uv run check.py` checks formatting, type hints, and import order.

5. **Key safety:** Before commit, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` confirms no keys are staged.

