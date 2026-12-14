# Module 5: Execution Plan

## Files to change

### `links.py` (modify)
Fill in four empty functions with these implementations:

1. **`sign(payload: str, key: bytes) -> str`**  
   Import `hmac` and `hashlib`. Compute HMAC-SHA256 of payload (encoded as UTF-8) with the key, return as 64 lowercase hex characters using `.hexdigest()`.

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**  
   Join claim_id, decision, and expires_at with dots. Call `sign()` on this payload. Return payload + "." + signature.

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**  
   Split token by dots. Validate it has exactly 4 parts. Validate claim_id matches pattern `EXP-\d+`, decision is "approve" or "reject", expiry is 1-12 digits, signature is 64 hex chars. If invalid, return `("invalid", "", "")`. Recompute signature over first three parts and compare with `hmac.compare_digest()`. If mismatch, return `("invalid", "", "")`. Check if `now >= int(expiry)`. If expired, return `("expired", claim_id, decision)`. Otherwise return `("ok", claim_id, decision)`.

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**  
   Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`. Get the row count from cursor. Return `True` if row count is 1, `False` otherwise. Do not commit.

## Tests to run

1. **Module 5 tests**: `uv run pytest tests/test_module5.py` — all 10 tests must pass
2. **All tests**: `uv run pytest` — ensure earlier modules' tests still pass
3. **Terminal list command**: `uv run approvals.py list` — verify it shows a waiting claim with links
4. **Terminal decide command**: `uv run approvals.py decide "<approve_link>"` — verify it records the decision once
5. **System check**: `uv run check.py` — all checks must pass

## What we will not do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given and locked)
- We will not add new functions beyond the four required in `links.py`
- We will not modify the token format or add additional validation beyond what the requirements specify
- We will not add logging or print statements to the functions in `links.py`
