# Module 5: Requirements

## Goal

Implement four functions in `links.py` that create and verify signed approval links for the manager, ensuring links cannot be forged and only the first decision is recorded.

## Functional Requirements

### FR1: Create signed tokens
`sign()` computes an HMAC-SHA256 signature over a payload string using a secret key, returning 64 lowercase hexadecimal characters. `make_token()` builds a token in the form `claim_id.decision.expiry.signature` where the signature covers the first three dot-joined parts.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature format and that different inputs produce different signatures.

### FR2: Validate token structure and signature
`check_token()` validates that a token has exactly four dot-separated parts: a claim ID matching the pattern `EXP-\d+`, a decision of "approve" or "reject", an expiry of 1-12 digits, and a 64-character hex signature. It recomputes the signature and compares it using `hmac.compare_digest()` (never `==`) to prevent timing attacks.

**Test:** `test_a_good_link_works` confirms valid tokens pass. `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, and `test_a_badly_formed_token_is_refused` verify that any alteration or malformed structure returns `("invalid", "", "")`.

### FR3: Enforce token expiry
A token is expired if the current time is greater than or equal to the expiry timestamp. An expired token returns `("expired", claim_id, decision)` with the extracted values, while a valid token returns `("ok", claim_id, decision)`.

**Test:** `test_an_expired_link_is_refused` checks that tokens expiring in the past or at exactly the current moment are refused.

### FR4: Record decision atomically
`record_decision()` uses one guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count is 1 if this was the first click (function returns True), or 0 if already decided (function returns False). The function does not commit; the caller manages the transaction.

**Test:** `test_the_first_click_records_the_decision` verifies the first click updates the status. `test_a_second_click_changes_nothing` confirms a second click returns False and leaves the first decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` ensures claims in other states are not modified.

## Guardrails

**G1: Forgery protection**  
Every signature is computed with HMAC-SHA256 using a secret key stored in `data/approval.key` that never leaves `approvals.py`. Changing any character in the token's claim ID, decision, or expiry invalidates the signature. Code enforces this by recomputing the signature and comparing with `hmac.compare_digest()`, which takes constant time regardless of how many characters match, preventing attackers from learning anything about the correct signature through timing measurements.

**G2: First decision is final**  
The WHERE clause `status = 'manager_review'` in the UPDATE ensures that only waiting claims can be decided. Once a claim's status changes from `manager_review` to `approved` or `rejected`, the WHERE clause no longer matches, so the row count is zero and the function returns False. This works even if two clicks arrive at the same moment because the database executes the UPDATE atomically within the transaction.

**G3: Key secrecy**  
`data/approval.key` is already in `.gitignore`. The functions in `links.py` receive the key as a parameter from `approvals.py` but never print, log, or store it elsewhere. The key check at Finish stage verifies no key has been staged for commit.
