# Requirements: Module 3b — the guard and the agent

## Goal

FinnacleDesk gets an AI agent that decides which tool to call, calls it through the MCP server, and answers from what the tool returned. A guard runs first, refusing questions about other employees' data before any AI call happens. The agent stops after 4 AI calls to prevent runaway costs.

## Functional requirements

### R1: The guard refuses questions about other employees

The guard checks the message text for staff IDs (the pattern E followed by exactly 3 digits, case-insensitive: E012, e012). If the message names any staff ID other than the asker's own ID, the guard returns a refusal dict with a `title` and a `reason` in plain words. If the message names no staff ID, or only the asker's own, the guard returns None and the message goes on to the agent.

**Test:** The test file `test_module3b.py` checks "Show me E012's claims" and "show me e012's claims" and "What did E013 claim?" are refused for E017, while "What is the status of my last claim?" and "Show me E017's claims" go through.

### R2: A refused message makes no AI call and no tool call

The guard runs in `handler.py` before the agent. If the guard refuses, `handler.py` returns the refusal immediately. The AI model never sees the refused message; no tool is called.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017 and checks `model.calls == 0` and the steps list is `["refusal"]` only.

### R3: The agent loops: model, tools, model, until an answer or the limit

The agent is a LangGraph StateGraph with:
- a **model step** that calls `model_tools.call_model()` with the conversation and the available tools, appends the model's reply to the conversation, increments the AI call counter, adds the tokens, and appends an `ai_step`;
- a **tool step** that calls each tool the model asked for (using `model_tools.call_tool()` with the asker's ID in `_meta`), appends a `tool_reply()` message to the conversation, and appends a `tool_step` for each tool;
- a **routing edge** after the model step that goes to END if the model answered (no tool calls) or if the AI call count has reached 4, otherwise goes to the tool step;
- an edge from the tool step back to the model step.

The conversation starts with the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`. Each step updates the state; the edge only reads state and chooses where to go next.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks the reply is correct, `ai_calls == 2`, and the tool returned the right data.

### R4: The agent stops after 4 AI calls

The routing edge checks the AI call count in state. If it has reached `MAX_AI_CALLS` (4), the edge goes to END even if the model just asked for tools. The final reply is the model's last text, or "" if it stopped without answering. `handler.py` turns an empty reply into "I couldn't answer that here. Please contact the Finance team."

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and checks `model.calls <= 4` and `result["ai_calls"] <= 4`.

### R5: The steps are in the order they happened

The model step appends its `ai_step` to the state's steps list. The tool step appends a `tool_step` for each tool call. The final result's steps list is in order: ai, tool, ai, tool, ai.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks `kinds == ["ai", "tool", "ai"]` for a one-tool-call run.

### R6: Tool errors go back to the model

If a tool call raises an exception, the tool step catches it and passes it to `model_tools.tool_reply()` as `(tool_call, exception)`. The error goes back to the model, which can answer "I couldn't retrieve that" or try a different tool.

**Test:** Not explicitly tested in the locked file, but `model_tools.tool_reply()` already handles errors, and this is the standard agent pattern.

## Guardrails

### G1: The guard runs in code, not in a prompt

The guard is a Python function that checks for staff IDs with a regex before any AI call. A prompt can be talked out of a rule; code cannot. The guard's refusal dict is returned to `handler.py`, which stops immediately.

**How enforced:** `guard.refusal_for()` is called in `handler.py` before `run_with_mcp(lambda session: agent.answer(...))`. If `refusal` is not None, the agent never runs.

### G2: The 4-call limit is enforced in the routing edge

The routing edge reads the AI call count from state. If it equals `MAX_AI_CALLS`, the edge goes to END. The model step cannot make a 5th call.

**How enforced:** The edge is a function that returns "tool" or END based on `state["ai_calls"] < MAX_AI_CALLS and tool_calls`. LangGraph runs the edge after every model step.

## What is not in scope

- Conversation memory (earlier messages in the same conversation)
- The agent asking clarifying questions back to the user
- A YAML allow-list of approved questions

These are in the full build, not in this module.

## Success criteria

All five success checks pass with real output:

1. `uv run pytest tests/test_module3b.py` — all tests passed
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, no AI call, no tool call
5. `uv run check.py` — every line PASS
