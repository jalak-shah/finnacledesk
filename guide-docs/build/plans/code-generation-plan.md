# Code Generation Plan — Module 3b: The Guard and the Agent

## Step 1: Implement the guard in guard.py
- [x] Import `re` for regex matching
- [x] Write a regex pattern to find employee IDs: `r'\bE\d+\b'` with `re.IGNORECASE`
- [x] In `refusal_for(text, asker_id)`:
  - Find all employee IDs in the text with `re.findall()`
  - For each found ID, compare it to `asker_id` (case-insensitive)
  - If any ID differs from the asker's, return `{"title": "Access restricted", "reason": "You can only view your own expense claims."}`
  - If no other employee IDs found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, START, END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the State TypedDict
- [x] Create `State(TypedDict)` with fields:
  - `conversation: list` — Gemini Content objects
  - `reply: str` — the model's final text answer
  - `steps: list` — step dicts for "What I did"
  - `ai_calls: int` — count of AI calls made
  - `tokens: dict` — keys: input_tokens, output_tokens, total_tokens
  - `tool_results: list` — dicts with "name" and "data"

## Step 4: Write the model_step function
- [x] Define `async def model_step(state: State) -> State:`
- [x] Get tools from the state or call `await list_tools(session)` (session needs to be accessible)
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Increment `state["ai_calls"]` by 1
- [x] Sum tokens: add `result["usage_metadata"]` to `state["tokens"]` values
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Store `result["tool_calls"]` in state for the routing edge to check
- [x] Return the updated state

## Step 5: Write the tool_step function
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Get the tool calls from state (stored in model_step)
- [x] For each tool call:
  - Call `result = await call_tool(session, call.name, call.args, asker_id)` (session and asker_id need to be accessible)
  - Append `tool_step(call.name, result, seconds)` to `state["steps"]` (track time if needed, or use 0)
  - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Build the tool reply: `calls_and_results = [(call, result) for call, result in zip(tool_calls, results)]`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the updated state

## Step 6: Write the routing function
- [x] Define `def route_after_model(state: State) -> str:`
- [x] Check if the model asked for tools AND `state["ai_calls"] < MAX_AI_CALLS`
- [x] If true, return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build the StateGraph
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Add edge from START to "model": `graph.add_edge(START, "model")`
- [x] Add conditional edges from "model": `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from "tools" back to "model": `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 8: Implement the answer() function wrapper
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Get tools: `tools = await list_tools(session)`
- [x] Create initial state dict with:
  - `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `reply` = `""`
  - `steps` = `[]`
  - `ai_calls` = `0`
  - `tokens` = `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}`
  - `tool_results` = `[]`
- [x] Make tools, session, and asker_id accessible to the step functions (closure, or pass in state)
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with:
  - `reply`: `final_state["reply"]`
  - `steps`: `final_state["steps"]`
  - `ai_calls`: `final_state["ai_calls"]`
  - `input_tokens`, `output_tokens`, `total_tokens` from `final_state["tokens"]`
  - `tool_results`: `final_state["tool_results"]`

## Step 9: Handle the closure/context issue
- [x] Pass `session`, `asker_id`, and `tools` to the step functions
- [x] Options:
  - A: Define the steps inside `answer()` as closures that capture `session`, `asker_id`, `tools`
  - B: Store them in the state (adds clutter)
  - C: Use functools.partial (more complex)
- [x] Choose option A for simplicity: define `model_step` and `tool_step` inside `answer()`

## Step 10: Store tool_calls in state for routing
- [x] Add a `tool_calls` field to the State TypedDict
- [x] In `model_step`, set `state["tool_calls"] = result["tool_calls"]`
- [x] In `route_after_model`, check `if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS`
- [x] In `tool_step`, read `tool_calls = state["tool_calls"]`

## Implementation notes
- The step functions are `async def` because they call async helpers (`call_model`, `call_tool`, `list_tools`)
- LangGraph supports async nodes; use `await app.ainvoke()` to run the graph
- Time tracking for tool steps: `call_tool()` doesn't return timing, so use 0 for now or wrap it with `time.time()` before/after
- The routing function is sync (not async) because it only reads state and returns a string
