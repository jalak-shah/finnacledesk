# Requirement Verification Questions — Module 3b

## Question 1: Staff ID pattern matching
When checking if a message mentions another employee's ID, should the guard:

**A. Match only the exact format E followed by digits (E012, E017), case-insensitive** ✓ Recommended  
The tests show `E012`, `e012`, and `E013` being caught. This is simple and clear.

**B. Also match variations like "employee 012" or "staff 012"**  
More comprehensive but adds complexity.

**C. Match any E-digit pattern anywhere in the text, even inside words**  
Could cause false positives.

**D. Other (please describe)**

[Answer]: A

**Why A:** The locked tests explicitly check `E012`, `e012`, and `E013`, showing the pattern is E followed by digits. Keeping it simple reduces false positives.

---

## Question 2: Refusal message wording
What should the guard's refusal title and reason say?

**A. Title: "Access restricted", Reason: "You can only view your own expense claims."** ✓ Recommended  
Clear, polite, and explains the boundary.

**B. Title: "Unauthorized", Reason: "Cannot access other employees' data."**  
More formal but sounds harsh.

**C. Title: "Not allowed", Reason: "This request is about another employee."**  
Less specific about why.

**D. Other (please describe)**

[Answer]: A

**Why A:** It's friendly, explains the rule clearly, and matches the help desk's tone. The student is learning about guardrails, so the reason should be explicit.

---

## Question 3: LangGraph state structure
What should the agent's state TypedDict contain?

**A. conversation (list), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list)** ✓ Recommended  
Covers everything the return dict needs, plus the conversation history for Gemini.

**B. Only conversation and reply, calculate the rest at the end**  
Simpler but loses information during the loop.

**C. Add a "max_calls_reached" flag**  
Unnecessary; the routing edge can check ai_calls directly.

**D. Other (please describe)**

[Answer]: A

**Why A:** The locked tests check `result["ai_calls"]`, `result["input_tokens"]`, and `result["steps"]` in order. The state needs to track all of these as the agent runs.

---

## Question 4: When should the agent stop?
The routing edge should end the graph when:

**A. ai_calls >= MAX_AI_CALLS, OR the model returned text (not a tool request)** ✓ Recommended  
Enforces the 4-call limit and stops when the model answers.

**B. ai_calls > MAX_AI_CALLS, OR the model returned text**  
Off-by-one: would allow 5 calls.

**C. Only when ai_calls >= MAX_AI_CALLS**  
The agent would never return an answer.

**D. Other (please describe)**

[Answer]: A

**Why A:** The test `test_the_agent_stops_after_four_ai_calls` expects `model.calls <= 4`, and the success criteria say "after 4 AI calls". The model's final text answer should also end the loop.

---

## Question 5: Where should tokens be summed?
Input/output/total tokens from each AI call should be:

**A. Summed in the model step, stored in state["tokens"]** ✓ Recommended  
The model step has the usage_metadata; sum it there.

**B. Summed at the end, after the graph finishes**  
Works but means the state doesn't reflect totals during the run.

**C. Summed in the routing edge**  
LangGraph ignores state changes in edges.

**D. Other (please describe)**

[Answer]: A

**Why A:** The workflow rule says "Change state only inside the steps (nodes)." Summing in the model step keeps the state accurate throughout.

---

## Question 6: How should tool results be stored?
When a tool runs, its result should be:

**A. Appended to state["tool_results"] as {"name": tool_name, "data": result}** ✓ Recommended  
The locked test checks `result["tool_results"]` and expects this exact structure.

**B. Stored as a dict keyed by tool name**  
Loses information if a tool runs twice.

**C. Only kept in the conversation for Gemini, not in state**  
The handler needs tool_results to extract citations.

**D. Other (please describe)**

[Answer]: A

**Why A:** The test `test_the_agent_calls_the_tool_then_answers` looks for `[r["data"] for r in result["tool_results"] if r["name"] == "get_my_expense_claims"]`. The structure is fixed.

---

## Assumptions

1. **Staff IDs are always uppercase E followed by three digits in the data**, but people may type them in lower case. The guard will match case-insensitively.

2. **The asker's own ID in a message is not a privacy violation.** For example, E017 asking "Show me E017's claims" should not be refused. Only a different ID triggers the guard.

3. **The agent uses `model_tools.list_tools()` once at the start** to get the MCP server's tools, then passes them to every `call_model()`.

4. **LangGraph's `StateGraph` will be set up with `add_node()` for the model and tool steps, `add_edge()` from START to the model, and `add_conditional_edges()` from the model to route to the tool step or END.**

5. **The model step appends its reply Content to the conversation**, as `model_tools.call_model()` returns the Content object that Gemini expects back unchanged.

6. **The tool step calls all tools the model requested in parallel** (if more than one), then appends `tool_reply()` to the conversation. The locked tests only show one tool call at a time, but Gemini can request multiple.
