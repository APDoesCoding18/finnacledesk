# Module 5: Code Generation Plan

## Steps

- [x] **Step 1:** Import required modules at the top of `links.py` (hmac, hashlib, re for pattern validation)

- [x] **Step 2:** Implement `sign(payload: str, key: bytes) -> str`
  - Encode payload as UTF-8 bytes
  - Create HMAC using `hmac.new()` with key, payload bytes, and `hashlib.sha256`
  - Return hexdigest (64 lowercase hex characters)

- [x] **Step 3:** Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
  - Build payload string: f"{claim_id}.{decision}.{expires_at}"
  - Call `sign(payload, key)` to get signature
  - Return f"{payload}.{signature}"

- [x] **Step 4:** Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
  - Split token by "." into parts
  - Validate structure: exactly 4 parts, return ("invalid", "", "") if not
  - Extract claim_id, decision, expiry_str, signature from parts
  - Validate claim_id matches pattern `^EXP-\d+$` using regex
  - Validate decision is "approve" or "reject"
  - Validate expiry_str is 1-12 digits
  - Validate signature is exactly 64 hex characters (0-9a-f)
  - If any validation fails, return ("invalid", "", "")
  - Recompute expected signature: `sign(f"{claim_id}.{decision}.{expiry_str}", key)`
  - Compare signatures using `hmac.compare_digest(signature, expected_sig)`
  - If signatures don't match, return ("invalid", "", "")
  - Parse expiry as int and check if now >= expiry
  - If expired, return ("expired", claim_id, decision)
  - Otherwise return ("ok", claim_id, decision)

- [x] **Step 5:** Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
  - Execute UPDATE with guarded WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - Pass parameters: (new_status, claim_id)
  - Get rowcount from cursor
  - Return True if rowcount == 1, False otherwise
  - Do not call commit()

- [x] **Step 6:** Run `uv run pytest tests/test_module5.py` and verify all tests pass

- [x] **Step 7:** Run `uv run pytest` and verify all earlier tests still pass

- [x] **Step 8:** Run `uv run check.py` and verify all checks pass
