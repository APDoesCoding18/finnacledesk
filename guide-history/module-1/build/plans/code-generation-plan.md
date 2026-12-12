# Code Generation Plan - Module 1

## Implementation Steps for `call_gemini()` in gemini_client.py

### Step 1: Set up timing measurement
- [x] Record the start time using `time.time()` before any API calls
- [x] Store it in a variable `start_time`

**Why:** We need to measure the total duration including all retry attempts (FR4).

---

### Step 2: Define the inner function that calls Gemini
- [x] Create an inner function `_make_call()` that will be decorated with `@retry`
- [x] Inside this function, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Tenacity's `@retry` decorator needs to wrap the actual API call. By putting it in an inner function, we can measure total time including retries from outside, and the decorator handles all retry logic (FR5).

---

### Step 3: Apply retry decorator to inner function
- [x] Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`

**Why:** This gives us exactly 3 attempts with exponential backoff: wait 1s, 2s, 4s between attempts. The `reraise=True` ensures the final exception is raised if all attempts fail (FR5, FR6).

---

### Step 4: Call the retry-wrapped function
- [x] Wrap the call to `_make_call()` in a try/except block
- [x] In the try block: `response = _make_call()`
- [x] In the except block: catch `Exception` and raise `GeminiAPIError("Failed after 3 attempts")`

**Why:** After 3 failed attempts, tenacity re-raises the last exception. We catch it and convert it to our custom `GeminiAPIError` with a short message (FR6).

---

### Step 5: Extract the response text
- [x] Get the reply text: `reply = getattr(response, "text", "")`
- [x] This handles both present and missing text fields by defaulting to empty string

**Why:** The response might not have a text field, and we need to return "" in that case (FR2).

---

### Step 6: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata`
- [x] Create a dict with three fields:
  - `"input_tokens": response.usage_metadata.prompt_token_count`
  - `"output_tokens": response.usage_metadata.candidates_token_count`
  - `"total_tokens": response.usage_metadata.total_token_count`

**Why:** These are the real token counts from Gemini that LangSmith uses for cost calculation. We read them directly, never estimate (FR3).

---

### Step 7: Calculate duration and return result
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Return a dict with three keys: `reply`, `usage_metadata`, and `duration`

**Why:** We need to report how long the entire operation took, including retries and waits (FR4).

---

### Step 8: Remove the NotImplementedError line
- [x] Delete the `raise NotImplementedError("Module 1: fill in call_gemini()")` line

**Why:** This placeholder prevents the function from running. Once we have our implementation, it needs to be removed.

---

## Summary

The implementation is a single function body (~25-30 lines) that:
1. Records start time
2. Defines an inner function with the Gemini API call
3. Decorates the inner function with `@retry` for automatic retries
4. Calls the inner function and catches final failures
5. Extracts text, token counts, and duration
6. Returns the result dict

All imports and the `@traceable` decorator are already in place and must not be changed.
