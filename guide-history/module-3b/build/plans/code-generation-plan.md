# Code generation plan: Module 3b

## Step 1: Implement guard.py
- [x] Import `re` for regex matching
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall(r'\b[Ee]\d{3}\b', text)` to find all staff IDs in the message
  - [x] Normalize both found IDs and asker_id to uppercase for comparison
  - [x] Check if any found ID (uppercased) is not equal to asker_id (uppercased)
  - [x] If yes, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
  - [x] Otherwise return None

## Step 2: Implement agent.py - imports and state
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import `ClientSession` from `mcp`
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Define `State` as a TypedDict with fields: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list)

## Step 3: Implement agent.py - model_node
- [x] Define `async def model_node(state: State, session: ClientSession, tools: list) -> dict`
- [x] Call `call_model(state["conversation"], tools)` and await the result
- [x] Append the result's `content` to the conversation
- [x] Increment `ai_calls` by 1
- [x] Add the result's tokens to `input_tokens`, `output_tokens`, `total_tokens`
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to steps
- [x] If result has text, update `reply` to that text
- [x] Store `tool_calls` in state (a new field we'll add, or just check in routing)
- [x] Return the state updates as a dict

## Step 4: Implement agent.py - tool_node
- [x] Define `async def tool_node(state: State, session: ClientSession, asker_id: str, tool_calls: list) -> dict`
- [x] For each tool_call in the last model's tool_calls:
  - [x] Wrap `call_tool(session, tool_call.name, tool_call.args, asker_id)` in try/except
  - [x] Time the call with `start = time.time()`, `seconds = time.time() - start`
  - [x] On success, append `tool_step(tool_call.name, result, seconds)` to steps
  - [x] On exception, append `tool_step(tool_call.name, exception, seconds)` to steps
  - [x] Append `{"name": tool_call.name, "data": result}` to tool_results (only if not exception)
  - [x] Collect `(tool_call, result_or_exception)` for tool_reply
- [x] Call `tool_reply(calls_and_results)` to build the reply Content
- [x] Append that Content to conversation
- [x] Return the state updates

## Step 5: Implement agent.py - routing_edge
- [x] Define `def routing_edge(state: State) -> str`
- [x] Get the last message from conversation (the model's most recent reply)
- [x] Check if it has any function_call parts
- [x] If no tool calls, return END
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return END
- [x] Otherwise return "tool"

## Step 6: Implement agent.py - build and run the graph
- [x] In `answer(session, text, asker_id)`:
  - [x] Get tools with `await list_tools(session)`
  - [x] Create initial state dict with conversation starting with user's message, all counters at 0, empty lists
  - [x] Create `StateGraph(State)`
  - [x] Add node "model" with a lambda that calls model_node with session and tools
  - [x] Add node "tool" with a lambda that calls tool_node with session, asker_id, and the tool_calls from state
  - [x] Add conditional edge from "model" using routing_edge, mapping "tool" to "tool" and END stays as END
  - [x] Add edge from "tool" back to "model"
  - [x] Set "model" as entry point with `set_entry_point("model")`
  - [x] Compile the graph
  - [x] Invoke the graph with the initial state
  - [x] Extract final state and return dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Notes
- The model_node and tool_node need access to `session`, `tools`, and `asker_id`, which aren't part of State. I'll use closures or pass them via functools.partial.
- The tool_calls from the model's reply need to be accessible in both routing_edge and tool_node. I'll add a `tool_calls` field to State.
- LangGraph nodes return a dict of updates to merge into state, not the whole state.
