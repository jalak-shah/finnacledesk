# Module 5: Code generation plan

## Step 1: Import the required modules
- [x] Add `import hmac` and `import hashlib` at the top of links.py
- [x] Add `import re` for pattern matching in check_token()

## Step 2: Implement sign()
- [x] Create HMAC object with hashlib.sha256 and the key
- [x] Update the HMAC with payload encoded as UTF-8
- [x] Return the hexdigest (automatically 64 lowercase hex characters)

## Step 3: Implement make_token()
- [x] Build the payload as f"{claim_id}.{decision}.{expires_at}"
- [x] Call sign(payload, key) to get the signature
- [x] Return f"{payload}.{signature}"

## Step 4: Implement check_token()
- [x] Split the token on "." and check that it has exactly 4 parts
- [x] Extract claim_id, decision, expires_at_str, and provided_signature
- [x] Validate claim_id matches pattern `^EXP-\d+$` using re.match()
- [x] Validate decision is "approve" or "reject"
- [x] Validate expires_at_str is all digits using str.isdigit()
- [x] Validate provided_signature is exactly 64 hex characters using len() and str.isdigit/lowercase check
- [x] If any validation fails, return ("invalid", "", "")
- [x] Convert expires_at_str to int
- [x] Check if now >= expires_at; if so, return ("expired", claim_id, decision)
- [x] Compute the expected signature using sign() on the first three parts
- [x] Compare provided_signature with expected_signature using hmac.compare_digest()
- [x] If signatures don't match, return ("invalid", "", "")
- [x] If all checks pass, return ("ok", claim_id, decision)

## Step 5: Implement record_decision()
- [x] Execute UPDATE with: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: (new_status, 'manager', claim_id, 'manager_review')
- [x] Get the row count from cursor.rowcount
- [x] Return True if rowcount == 1, False otherwise
- [x] Do not call conn.commit()

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all pass
- [x] Run `uv run pytest` and verify all tests pass
- [x] Run `uv run check.py` and verify all checks pass

