# Module 5: Requirements Verification Questions

This module implements four functions in `links.py` to create and verify signed approval links and ensure only the first decision is recorded.

## Questions

### Q1: Token expiry boundary condition
When checking if a token is expired, should a token that expires exactly at the current moment (`expires_at == now`) be treated as expired or valid?

A. Treat it as expired (expires_at must be strictly greater than now)  
B. Treat it as valid (expires_at must be strictly greater than or equal to now)  
C. Treat it as expired if exactly equal, valid if greater  
D. Other (please describe)

**Recommended: A** — The test `test_an_expired_link_is_refused` expects `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, showing that a token expiring at exactly NOW should be refused.

[Answer]: A

### Q2: Invalid claim_id format
The token format requires claim IDs to look like `EXP-0035`. Should `check_token()` validate that the claim ID matches this pattern exactly, or accept any non-empty string in that position?

A. Validate the pattern strictly (EXP- followed by digits)  
B. Accept any non-empty string as a claim ID  
C. Validate only that it's not empty  
D. Other (please describe)

**Recommended: A** — The docstring says "claim IDs look like EXP-0035" and the test `test_a_badly_formed_token_is_refused` checks various malformed tokens, suggesting strict validation.

[Answer]: A

### Q3: Database error handling in record_decision()
If the UPDATE in `record_decision()` fails due to a database error (e.g., constraint violation, locked database), should the function catch and handle the exception, or let it propagate to the caller?

A. Let exceptions propagate (caller handles errors)  
B. Catch SQLite exceptions and return False  
C. Catch all exceptions and return False  
D. Other (please describe)

**Recommended: A** — The function's docstring doesn't mention error handling, and `approvals.py` wraps the call in a try-except that rolls back on "BaseException", showing the caller expects to handle errors.

[Answer]: A

## Assumptions

1. **Signature encoding**: The signature is computed over the UTF-8 bytes of the payload string "claim_id.decision.expiry" and returned as lowercase hexadecimal.

2. **Token structure**: The token is exactly four dot-separated parts: `claim_id.decision.expiry.signature`. Any other structure (fewer or more parts) is invalid.

3. **Decision values**: Only "approve" and "reject" are valid decision values in a token. Any other value makes the token invalid.

4. **Expiry format**: The expiry is a string of 1 to 12 digits representing seconds since Unix epoch. Any non-digit character or empty string makes the token invalid.

5. **Signature length**: The signature must be exactly 64 hexadecimal characters (32 bytes in hex). Any other length makes the token invalid.

6. **Database state**: `record_decision()` assumes the claims table exists and has columns `status` and `decided_by`, and that the claim_id exists (the row count distinguishes "already decided" from "claim not found").

7. **Thread safety**: The guarded UPDATE in `record_decision()` provides atomicity within a single database connection's transaction. `approvals.py` manages the transaction boundaries.
