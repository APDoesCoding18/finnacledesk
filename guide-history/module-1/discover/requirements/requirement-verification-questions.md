# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on transient errors
When Gemini returns a temporary error (like 503 "model overloaded"), should we retry on **all exceptions** or only specific types?

**Options:**
- A) Retry on all exceptions from Gemini (RuntimeError, network errors, etc.) ✓ **Recommended**
- B) Retry only on specific HTTP status codes (503, 429)
- C) Retry only on timeout errors
- D) Other (please describe)

**Why A:** The tests show a RuntimeError("503 The model is overloaded") being retried, suggesting we should retry broadly. This handles network issues, rate limits, and temporary unavailability.

[Answer]: A

---

## Question 2: What to do when Gemini returns no text
If the Gemini response has no `.text` field (empty or missing), what should the reply be?

**Options:**
- A) Return an empty string "" ✓ **Recommended**
- B) Return a placeholder like "[No response]"
- C) Raise GeminiAPIError
- D) Other (please describe)

**Why A:** The docstring says `reply: the answer's text ("" if there is none)`, explicitly stating to return empty string.

[Answer]: A

---

## Question 3: Timing measurement scope
Should the `duration` field measure only the successful API call, or include all retry attempts?

**Options:**
- A) Only the final successful call time
- B) Total time including all retries and waits ✓ **Recommended**
- C) Only the actual API call time (no retry waits)
- D) Other (please describe)

**Why B:** The docstring says "the seconds the call took, including any retries." The desk needs to know the real time the employee waited.

[Answer]: B

---

## Question 4: Error message on final failure
After 3 failed attempts, what should the GeminiAPIError message say?

**Options:**
- A) "Failed after 3 attempts" ✓ **Recommended**
- B) Include the last error details
- C) Just "API Error"
- D) Other (please describe)

**Why A:** The module prompt says "raise GeminiAPIError with a short message." Simple and clear is better for the handler to turn into a friendly reply.

[Answer]: A

---

## Question 5: Tenacity decorator vs manual retry
Should we use the `@retry` decorator from tenacity or implement retry logic manually?

**Options:**
- A) Use `@retry` decorator ✓ **Recommended**
- B) Manual try/except loop with time.sleep()
- C) Use a context manager
- D) Other (please describe)

**Why A:** The module prompt explicitly mentions tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. The decorator is cleaner and matches the prompt.

[Answer]: A

---

## Assumptions

1. **API key validation**: We assume `os.getenv("GEMINI_API_KEY")` returns a valid key; we don't validate it in the function (the check.py script validates environment setup).

2. **Model name**: We use the given `MODEL_NAME` constant exactly as provided.

3. **LangSmith tracing**: The existing `@traceable` decorator stays unchanged and handles all tracing automatically.

4. **Token count fields**: We assume the response always has `usage_metadata` with the three token count fields; if missing, we let it raise an AttributeError (this would be a Gemini API change, not our error).

5. **System instruction format**: We pass the system_instruction string exactly as provided to `GenerateContentConfig(system_instruction=...)`.
