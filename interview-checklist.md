# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in guide-history; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 1: My application consists of a chat page where user sends request to server, then server sends the question to the model which processes the request using the gemini api key, and then the response is displayed to the user. A handler bridges the gap between ai model and server, and handles error, missing text, calculates total duration of response-request including retries as well. The reason these many parts are used is for smooth coordination between all ui, server, and ai model layers of the server.
Module 3a: The architecture is designed to keep the AI tools secure and prevent one employee from accessing another employee's data. The MCP server runs separately to avoid affecting the main app if something goes wrong, while the runtime handles tool calls safely using separate threads, and the employee's ID is passed through the secure _meta channel instead of being controlled by the AI model. The empty Pydantic model also prevents the AI from passing another employee's ID, and reading the CSV directly keeps the code simple, ensuring that only the correct employee's expense claims are shown.
module 3b: The architecture uses LangGraph to manage how the AI works, decides when to call tools, and knows when to stop, instead of putting everything in one function. The TypedDict stores conversation details and tool results, while separate helper functions handle Gemini API calls, retries, and tracing, making the code easier to maintain and update. A security guard checks requests before they reach the AI, and a limit of 4 AI calls prevents unnecessary repeated calls and extra API usage, keeping the system safe and controlled.

2. Module 2: we have extracted embeddings from the handbook, we verify if the question embedding is matching similarly.

3. Module 3a: The agent cannot choose whose expense claims to access because the system controls the employee ID, not the AI model. This is ensured through multiple security layers: Pydantic prevents the model from passing an employee ID, the MCP metadata securely carries the asker's ID, and the tool filters the CSV to return only that employee's claims. If the employee ID is missing, the tool rejects the request, making sure that the AI cannot access another employee's data even if someone tries to trick it through a prompt.
module 3b: The agent cannot access another employee's data because guard.py checks for other employee IDs and blocks such requests before they reach the AI. Also, max ai calls = 4 ensures that the agent cannot make more than 4 AI calls, preventing endless loops and unnecessary API costs, while the guard uses fixed code instead of AI decisions, making it harder to bypass through prompt injection. Module 4: The agent is not allowed to write application code until the student has approved the requirements, execution plan, and code generation plan in writing in the chat. This is enforced through the workflow rule that mandates stopping after every stage and waiting for explicit student approval before proceeding to the next stage. Module 5: The AI assistant cannot create fake approval links or change a manager's decision after it has been recorded. This is protected using HMAC-SHA256 signatures, which require a secret key that the AI does not have, and a database check that only allows changes when a claim is still under manager review, ensuring that the manager's first decision remains final.

4. Module 1: We apply three retries, but if it fails we send the apology message to the user.

5. Module 1: currently, only mock data goes into model, the model keys are stored in .env
Module 3a: The model receives only the JSON output containing the asker's own expense claims, such as claim IDs, amounts, vendors, dates, and status, so it can answer questions about them. It never gets access to the original CSV, the employee ID, or any other employee's claims. 

6. module 2: we use vectors for storing our chunks, dictionaries for retrieving information.
   Module 3a: Module 3a only creates the tool for retrieving expense claims, but the AI agent that calls the tool is added in Module 3b. The tool runs almost instantly and has no API cost because it only reads a local CSV file, but users cannot ask questions through chat until the agent is built.
   module 3b: The system uses LangGraph's StateGraph to manage the agent's workflow and decide whether to call tools or stop based on the current situation. The State TypedDict stores and updates all important information, such as conversation history, token usage, steps, and tool results, so every part of the agent has access to the required context. Module 4: The system relies on a vector database (using ChromaDB with sentence transformers) to store and retrieve document embeddings, enabling semantic search through cosine similarity matching. This allows the RAG system to find the most contextually relevant documents for a query, rather than just keyword matching, which makes the AI responses more accurate and contextually appropriate. Module 5: The system uses HMAC-SHA256 to create secure signatures with a secret key, making it difficult to create fake approval links. If even one character in the link is changed, the signature becomes invalid, and hmac.compare_digest() helps prevent attackers from guessing the correct signature by checking how long the validation takes.
  
7. Module 1: one question "what is finnacledesk" gave 26 output tokens,and 3.2 response time.
   Module 2: It is based on the size of individual chunks and the number of it.
   module 3b: Each answer takes around 2–5 seconds and costs approximately $0.0003–$0.001, depending on the number of AI calls and tokens used. A typical message takes about 3.5 seconds with one AI call and one handbook search, while the agent can make up to 4 AI calls if more information is needed. Module 4: Each answer costs between $0.001 to $0.01 depending on the length of the retrieved context and response, with the main cost coming from the Gemini API tokens used for generation. The response time is typically 2-5 seconds, combining the time for embedding the query, searching the vector database, and generating the final answer through the LLM. Module 5: Handling approval links is very fast and has almost no cost because everything happens locally without making any AI API calls. The system only verifies the HMAC-SHA256 signature and updates the database, which takes just a few milliseconds and is handled directly by the application code.

8. Module 1: a chat agent which answers finance related questions.
   Module 2: a rag agent which fetches data from handbook and feeds it into the model
   Module 3a: I built the get_my_expense_claims MCP tool, which retrieves only the employee's own expense claims using their ID from metadata. I followed the G.U.I.D.E. classroom workflow, covering requirements, execution planning, code generation, testing, and final checks, with all 7 pytest tests passing and data isolation successfully verified.
   Module 3b: I built guard.py to block requests involving other employees' IDs before they reach the AI, and agent.py to manage the AI workflow using LangGraph, allowing up to 4 loops for calling Gemini and tools. I followed the G.U.I.D.E. workflow from planning and coding to testing with pytest and manual verification, and used model_tools.py to keep the agent's main logic separate from API calls and tool execution. Module 4: I built a complete RAG (Retrieval-Augmented Generation) system that combines ChromaDB vector storage with Google's Gemini LLM to answer questions using uploaded documents as context. I worked through the G.U.I.D.E harness, user stories, and execution plans first, then generating code only after student approval at each stage, finishing with tests and a commit. Module 5: I created four functions in links.py to generate and verify secure approval links using HMAC-SHA256 and ensure that only the manager's first decision is accepted. I followed the G.U.I.D.E. workflow from planning and implementation to testing, with all tests passing, and committed the code after checking that no secret keys were included.
   
