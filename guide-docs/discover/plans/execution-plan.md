# Execution Plan — Module 3b: The Guard and the Agent

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all employee IDs in the text (pattern: E followed by digits, case-insensitive)
- Compare each found ID to the asker's ID (case-insensitive comparison)
- If any found ID differs from the asker's ID, return `{"title": "Access restricted", "reason": "You can only view your own expense claims."}`
- Otherwise return None

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a `State` TypedDict with: conversation (list), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list)
- Create a `StateGraph(State)`
- Add a model step that:
  - Calls `list_tools(session)` on the first call (or pass tools from outside the step)
  - Calls `call_model(state["conversation"], tools)`
  - Increments `ai_calls`
  - Sums tokens into `state["tokens"]`
  - Appends `ai_step()` to `steps`
  - Appends the model's Content to `conversation`
  - Stores the reply text
- Add a tool step that:
  - Calls each requested tool with `call_tool(session, name, args, asker_id)`
  - Appends `tool_step()` to `steps` for each tool
  - Appends tool results to `tool_results` as `{"name": name, "data": result}`
  - Appends `tool_reply()` to `conversation`
- Add a routing edge from the model step that:
  - Returns "tools" if the model asked for tools AND `ai_calls < MAX_AI_CALLS`
  - Otherwise returns END
- Add an edge from START to the model step
- Add an edge from the tool step back to the model step
- Compile and invoke the graph with initial state
- Return the final state as a dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Tests to verify

The locked tests in `tests/test_module3b.py` cover:
- Guard refuses other employees' IDs (E012, e012, E013)
- Guard allows the asker's own ID or no ID
- Refused messages make no AI call and no tool call
- Agent calls tools then answers
- Steps are in order (ai, tool, ai)
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat page route

Additional manual tests from success criteria:
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
- `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call
- `uv run check.py` passes every line

## What will NOT be done

Per the module's scope and the classroom workflow rules:
- **Conversation memory across messages**: Not in this module. The full build has it; here each message is independent.
- **Questions back to the user**: The agent will not ask clarifying questions. If it can't answer, it will say so.
- **YAML allow-list of approved questions**: Not in this module. The facilitator's full build shows it; here only the guard runs.
- **Custom error handling for specific tool failures**: The agent will let tool errors propagate as-is for now.
- **Logging of refused messages**: The handler already logs refusals; no extra logging needed.
- **User stories**: The module prompt doesn't ask for them; execution plan comes directly after requirements.

## Order of work

1. Implement `guard.refusal_for()` with regex matching
2. Implement `agent.answer()` with LangGraph StateGraph
3. Run `uv run pytest tests/test_module3b.py`
4. Run the three manual tests from success criteria
5. Run `uv run check.py`
6. Fix any failures and re-run

The work stays in two files only: `guard.py` and `agent.py`. The given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`) and the locked test file do not change.
