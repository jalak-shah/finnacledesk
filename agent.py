"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state tracked through the graph."""
    conversation: list  # Gemini Content objects
    reply: str  # the model's final text answer
    steps: list  # "What I did" step dicts
    ai_calls: int  # count of AI calls made
    tokens: dict  # input_tokens, output_tokens, total_tokens
    tool_results: list  # dicts with "name" and "data"
    tool_calls: list  # tool calls from the last model response


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the MCP server's tools once
    tools = await list_tools(session)
    
    # Define the model step as a closure to capture session, asker_id, and tools
    async def model_step_fn(state: State) -> State:
        """Call the AI model with the conversation and tools."""
        result = await call_model(state["conversation"], tools)
        
        # Increment AI call count
        state["ai_calls"] += 1
        
        # Sum tokens
        usage = result["usage_metadata"]
        state["tokens"]["input_tokens"] += usage["input_tokens"]
        state["tokens"]["output_tokens"] += usage["output_tokens"]
        state["tokens"]["total_tokens"] += usage["total_tokens"]
        
        # Append the AI step to steps
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Append the model's Content to the conversation
        state["conversation"].append(result["content"])
        
        # Store the reply text if the model gave one
        if result["text"]:
            state["reply"] = result["text"]
        
        # Store tool calls for the routing edge
        state["tool_calls"] = result["tool_calls"]
        
        return state
    
    # Define the tool step as a closure to capture session and asker_id
    async def tool_step_fn(state: State) -> State:
        """Call the tools the model requested."""
        tool_calls = state["tool_calls"]
        results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                results.append(result)
                seconds = round(time.time() - start, 2)
                
                # Append tool step to steps
                state["steps"].append(tool_step(call.name, result, seconds))
                
                # Append tool result to tool_results
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                results.append(e)
                seconds = round(time.time() - start, 2)
                state["steps"].append(tool_step(call.name, e, seconds))
                state["tool_results"].append({"name": call.name, "data": None})
        
        # Build the tool reply message for Gemini
        calls_and_results = list(zip(tool_calls, results))
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    # Define the routing function
    def route_after_model(state: State) -> str:
        """Route to tools if the model asked for them and we haven't hit the limit, else end."""
        if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Build the StateGraph
    graph = StateGraph(State)
    graph.add_node("model", model_step_fn)
    graph.add_node("tools", tool_step_fn)
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "tokens": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["tokens"]["input_tokens"],
        "output_tokens": final_state["tokens"]["output_tokens"],
        "total_tokens": final_state["tokens"]["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
