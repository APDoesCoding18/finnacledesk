# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini AI model and return the answer with accurate token counts and timing. The function must handle temporary failures with automatic retries, ensuring the help desk remains reliable even when the AI service is busy.

## Functional Requirements

### FR1: Call Gemini API with question and system instruction
The function must create a Gemini client using the API key from environment variable `GEMINI_API_KEY`, then call `generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, question text, and system instruction are passed correctly.

### FR2: Return the AI's answer text
Extract the response text from Gemini's reply. If the response has no text or the text is empty, return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's text response.

### FR3: Return real token counts from Gemini
Read three token counts from `response.usage_metadata`:
- `input_tokens` from `prompt_token_count`
- `output_tokens` from `candidates_token_count`
- `total_tokens` from `total_token_count`

Return these in a `usage_metadata` dict. Never estimate or calculate; always use Gemini's actual counts. LangSmith uses these numbers to calculate cost.

**Test:** `test_it_returns_the_real_token_counts` verifies all three counts are read from the response metadata and match the values {input_tokens: 12, output_tokens: 5, total_tokens: 17}.

### FR4: Measure total call duration including retries
Record the time before starting the first attempt and after getting a successful response. Return the elapsed time in seconds as `duration`. This must include all retry waits, so the desk knows the real wait time the employee experienced.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry failed calls automatically
If the call to Gemini raises any exception (network error, 503 overload, rate limit, etc.), wait and try again. Use tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, then 4s between retries

This handles temporary issues without bothering the user or the handler.

**Test:** `test_a_failure_is_retried` verifies that one failure triggers a second attempt that succeeds, resulting in 2 total calls.

### FR6: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, raise `GeminiAPIError` with the message "Failed after 3 attempts". The handler will catch this and show the employee a friendly message like "I'm having trouble connecting right now."

**Test:** `test_it_gives_up_after_three_attempts` verifies that 3 failures raise GeminiAPIError and no fourth attempt is made.

## Guardrails

### GR1: API key never leaves .env file
The key is read from the environment variable only. The function must never log it, print it, return it, or write it to any file. This prevents accidental key exposure in logs, traces, or version control.

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` directly in the client constructor. No logging of the key or client object.

**Test:** Manual check at Finish stage using `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing.

### GR2: Given decorators and imports remain unchanged
The `@traceable` decorator line above the function must stay exactly as given, so LangSmith receives the token counts and cost data. The imports, `MODEL_NAME`, and `GeminiAPIError` class are also given and must not change.

**Enforcement:** Only the function body between the docstring and `raise NotImplementedError` line is modified.

**Test:** Visual inspection that the `@traceable` line and imports match the original file.

### GR3: Tests remain locked
The file `tests/test_module1.py` is locked and must not be modified. This ensures the implementation meets the standard contract.

**Enforcement:** Only `gemini_client.py` body is changed; all given files stay as-is.

**Test:** Checklist confirms no changes to locked files.

## Success Verification

The module is complete when:

1. **All tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped without RUN_LIVE=1)
2. **CLI works with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing real token counts > 0
3. **All validation checks pass:** `uv run check.py` shows PASS for every line, including the Gemini API test
4. **No keys in staged files:** Key check command finds nothing before commit

