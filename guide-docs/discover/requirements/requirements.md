# Requirements — Module 3b: The Guard and the Agent

## Goal
Add a privacy guard and an AI agent to FinnacleDesk. The guard blocks questions about other employees' claims before any AI call. The agent runs a loop where the AI model decides which tool to call, the desk calls it, and the model answers from the tool's result. The agent enforces a strict limit of 4 AI calls per message to prevent runaway costs.

## Functional Requirements

### FR1: The guard refuses questions about other employees
The guard checks the message text for employee IDs (pattern: E followed by digits, like E012 or e012, case-insensitive). If the message names an employee ID other than the asker's own ID, the guard returns a refusal dict with a title and a reason. Otherwise it returns None and the message continues to the agent.

**How tested:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" is refused for E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" (asker's own) are not refused for E017.

### FR2: A refused message makes no AI call and no tool call
When the guard refuses a message, `handler.handle()` returns a refusal response immediately. The agent never runs. The response's steps show only one "refusal" step.

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count is 0 and the steps list is `["refusal"]` for a refused message.

### FR3: The agent calls tools the model requests, then returns its answer
The agent is a LangGraph StateGraph with two steps: a model step that calls Gemini, and a tool step that calls the requested MCP tools. A routing edge sends the work back to the model after a tool call, or ends when the model returns text (its answer) or when 4 AI calls have been made. The agent returns the final answer, the steps in order, the AI call count, token usage, and the tool results.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that the reply is the model's answer, `ai_calls == 2`, and the tool result contains the expected claim ID. `test_the_steps_are_in_the_order_they_happened` checks the steps list is `["ai", "tool", "ai"]`.

### FR4: The agent stops after at most 4 AI calls
If the model keeps asking for tools and never returns text, the agent must stop after 4 AI calls to prevent runaway token spending. The reply may be empty if the model gave no text.

**How tested:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and checks that the real call count and the returned `ai_calls` are both ≤ 4.

### FR5: Token usage is summed across all AI calls
The agent tracks input_tokens, output_tokens, and total_tokens, adding each AI call's usage_metadata to the totals.

**How tested:** `test_the_tokens_are_added_up` runs the agent with a fake model that makes 2 AI calls, each with 100 input, 20 output, and 120 total tokens, and checks the returned totals are (200, 40, 240).

### FR6: The agent works through the chat page's route
The agent must work when called through `POST /api/chat`, not only through `ask.py`. Each message gets its own MCP connection, so two messages in a row must both succeed.

**How tested:** `test_two_messages_in_a_row_through_the_chat_page` sends two identical messages through FastAPI's TestClient and checks both return status 200 and mention the expected claim ID.

## Guardrails

**Guardrail 1: Privacy is enforced in code, not in a prompt**  
A message naming another employee's ID is refused by `guard.refusal_for()` before `agent.answer()` runs, so the AI model never sees the question. A prompt can be talked out of a rule; code cannot. The guard uses a regex to find employee IDs in the text and compares each to the asker's ID.

**Guardrail 2: The agent's AI call limit is enforced in code**  
The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and ends the graph when true. The model cannot override this by asking for more tools. The limit is set to 4 to balance capability (the model can search the handbook, then read claims, then answer) with cost control.

## Implementation Notes

- The guard's refusal dict has two keys: `"title": "Access restricted"` and `"reason": "You can only view your own expense claims."`
- The agent's state is a TypedDict with: `conversation` (list of Gemini Content objects), `reply` (str), `steps` (list of step dicts), `ai_calls` (int), `tokens` (dict with input_tokens, output_tokens, total_tokens), and `tool_results` (list of dicts with "name" and "data").
- The model step increments `ai_calls`, sums tokens, appends the AI step dict to `steps`, appends the model's Content to `conversation`, and stores the reply text if the model gave one.
- The tool step calls each requested tool (using `call_tool()` with the asker_id in _meta), appends tool step dicts to `steps`, appends tool results to `tool_results`, and appends the tool_reply Content to `conversation`.
- The routing edge returns "tools" if the model asked for tools and `ai_calls < MAX_AI_CALLS`, else returns END.
