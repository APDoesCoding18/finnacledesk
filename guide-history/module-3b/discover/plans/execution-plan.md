# Execution plan: Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text: the pattern `\b[Ee]\d{3}\b` (word boundary, E or e, exactly 3 digits, word boundary)
- If any found ID is not the asker's ID (compare case-insensitively), return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
- Otherwise return None

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define the state TypedDict with: conversation (list of Content), reply (str), steps (list of dict), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list of dict)
- Create a StateGraph with that state
- Add the model node: calls `list_tools()` and `call_model()`, appends the model's Content to conversation, increments ai_calls, adds tokens, appends an ai_step, updates reply if the model gave text
- Add the tool node: for each tool call, calls `call_tool()` (wrapping exceptions), appends tool_step for each, appends the tool_reply() Content to conversation, records tool results
- Add the routing edge from model: goes to END if no tool_calls or ai_calls >= MAX_AI_CALLS, else goes to tool
- Add an edge from tool back to model
- Set model as the entry point
- Compile and invoke with the initial state (conversation starts with the user's message)
- Return the final state as a dict with reply, steps, ai_calls, tokens and tool_results

## Tests to run

After implementing:
1. `uv run pytest tests/test_module3b.py -v` — all 8 tests should pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should refuse with no AI or tool call
5. `uv run check.py` — all checks should pass

## What I will not do

- Add conversation memory (keeping earlier messages from the same conversation)
- Add questions back to the user (the agent asking for clarification)
- Add a YAML allow-list of approved questions
- Change any of the given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`)
- Change the locked test file `tests/test_module3b.py`

## Notes

- The state is a TypedDict so LangGraph knows which fields to merge when a node returns a partial update
- Both nodes are async functions since they call async helpers
- The routing edge is a function that takes state and returns "tool" or END (a LangGraph constant)
- Tool errors are caught in a try/except inside the tool node and passed to `tool_reply()` as the second item in the tuple
