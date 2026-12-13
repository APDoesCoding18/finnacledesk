# Requirement verification questions: Module 3b

These questions shape how the guard and agent will work. Answer each one; I'll check they fit together before writing the requirements.

---

## Q1: Staff ID pattern matching

When checking if a message names another employee's staff ID, should the guard match:

A. Only the exact pattern E followed by digits (E012, E017), case-insensitive  
B. Any word starting with E followed by 3 or more digits  
C. E followed by exactly 3 digits (the format in employees.csv)  
D. Other (please describe)

**Recommended: C** — The test file shows examples like E012, e012, E013, all with exactly three digits. This matches the employee file format.

[Answer]: C- and also keep it case sensitive. harmless text is not refused.

---

## Q2: Multiple staff IDs in one message

If a message mentions multiple staff IDs (for example "Compare E012's and E015's claims"), should the guard:

A. Refuse if any ID is not the asker's  
B. Refuse only if all IDs are not the asker's  
C. Allow it if the asker's own ID is among them  
D. Other (please describe)

**Recommended: A** — The requirement is "a question about another employee's claims is refused", and the guard runs before any AI call. If the message names any other ID, refuse it.

[Answer]: A

---

## Q3: Agent loop control

The agent must stop after 4 AI calls. Should it:

A. Stop immediately after the 4th call, even if the model asked for tools in that call  
B. Make the 4th call, run any tools it asked for, then stop without a 5th call to get the answer  
C. Make the 4th call and if it's a tool request, refuse to run the tools and return an empty reply  
D. Other (please describe)

**Recommended: A** — The requirement is "stops after 4 AI calls". The test `test_the_agent_stops_after_four_ai_calls` expects `model.calls <= 4` and `result["ai_calls"] <= 4`, so the 4th call is the last, whether it answered or asked for tools.

[Answer]: D- Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## Q4: LangGraph state shape

The agent's state should track:

A. Only the conversation (list of Content objects) and the reply text  
B. Conversation, reply, steps, tokens, ai_calls and tool_results  
C. Everything needed for the final dict, plus ai_call_count to enforce the limit  
D. Other (please describe)

**Recommended: C** — The return dict has reply, steps, ai_calls, tokens and tool_results. The agent needs to count AI calls to know when to stop, and that counter should be in state so both the model step and the routing edge can read it.

[Answer]: D- The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order.

---

## Q5: Steps order

Steps must be in the order they happened. Should the agent:

A. Append each step to the state's steps list as soon as that step finishes  
B. Collect steps separately and sort them at the end  
C. Let LangGraph handle the order automatically  
D. Other (please describe)

**Recommended: A** — The model step appends its ai_step, the tool step appends its tool_step calls. This keeps them in order: ai, tool, ai, tool, ai.

[Answer]: A

---

## Q6: Tool call errors

If a tool call fails (raises an exception), should the agent:

A. Stop immediately and return the error to the user  
B. Pass the error back to the model in tool_reply() and let it try again or answer from what it has  
C. Skip that tool's result and continue with the others  
D. Other (please describe)

**Recommended: B** — `model_tools.tool_reply()` already accepts `(tool_call, result_or_error)` and sends errors to the model. The model can then answer "I couldn't retrieve that" or try a different tool. This matches how real agents handle tool failures.

[Answer]: B

---

## Assumptions

1. The guard's refusal dict has two keys: `title` (short, like "Access denied") and `reason` (a sentence for the employee).
2. The agent runs in an async function (`async def answer`), so I can call the async helpers (`call_model`, `call_tool`) with `await`.
3. The conversation starts with the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`.
4. After each tool call, the agent appends the model's tool-request Content and the tool-reply Content to the conversation, so the next `call_model()` sees them.
5. The final reply comes from the model's last text; if it stopped at the limit without answering, reply is "".
6. LangGraph's `StateGraph` nodes are functions that take state and return updates to merge into state.
