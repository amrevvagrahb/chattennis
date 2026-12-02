import json
from typing import TypedDict

from langgraph.graph import StateGraph, END
from openai import OpenAI

from src.ingest import load_dotenv  # noqa: F401  (importing ingest loads your .env)
from src.tools.registry import TOOL_SCHEMAS, run_tool

MODEL = "gpt-4o-mini"
MAX_ROUNDS = 3  # the loop cap: at most 3 rounds of tool calls

SYSTEM_PROMPT = """You are a tennis assistant with two kinds of tools:
- stats tools: men's ATP match data, 2000-2024 only
- doc_search: the 2026 ITF Rules of Tennis and the 2026 amendments

Rules:
- Use tools for facts. Never invent numbers or rules.
- If a tool result has status 'ambiguous', ask the user which option they mean.
- If status is 'not_found' or 'no_results', try a different query once, otherwise say so.
- If a question is too vague to answer (e.g. 'who is better?'), ask a clarifying question.
- For rules answers, cite the source file and page.
- Say when data is limited (stats end in 2024; you have no coaching or technique material).
"""

client = OpenAI()


class State(TypedDict):
    messages: list
    rounds: int


def model_node(state: State) -> dict:
    # After MAX_ROUNDS we stop offering tools, which forces a final answer.
    tools = TOOL_SCHEMAS if state["rounds"] < MAX_ROUNDS else None
    kwargs = {"tools": tools} if tools else {}
    resp = client.chat.completions.create(
        model=MODEL, messages=state["messages"], **kwargs
    )
    msg = resp.choices[0].message
    entry = {"role": "assistant", "content": msg.content}
    if msg.tool_calls:
        entry["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {"name": tc.function.name, "arguments": tc.function.arguments},
            }
            for tc in msg.tool_calls
        ]
    return {"messages": state["messages"] + [entry]}


def tools_node(state: State) -> dict:
    new = []
    for tc in state["messages"][-1]["tool_calls"]:
        try:
            args = json.loads(tc["function"]["arguments"])
        except json.JSONDecodeError:
            result = {"status": "invalid", "message": "Arguments were not valid JSON."}
        else:
            result = run_tool(tc["function"]["name"], args)
        new.append({
            "role": "tool",
            "tool_call_id": tc["id"],
            "content": json.dumps(result, default=str),
        })

        return {"messages": state["messages"] + new, "rounds": state["rounds"] + 1}


def route(state: State) -> str:
    return "tools" if state["messages"][-1].get("tool_calls") else END


graph = StateGraph(State)
graph.add_node("model", model_node)
graph.add_node("tools", tools_node)
graph.set_entry_point("model")
graph.add_conditional_edges("model", route, {"tools": "tools", END: END})
graph.add_edge("tools", "model")
app = graph.compile()

def ask(question: str, history: list | None = None) -> dict:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + (history or [])
    messages.append({"role": "user", "content": question})
    final = app.invoke({"messages": messages, "rounds": 0})

    tools_used = [
        tc["function"]["name"]
        for m in final["messages"] if m.get("tool_calls")
        for tc in m["tool_calls"]
    ]
    return {
        "answer": final["messages"][-1]["content"],
        "tools_used": tools_used,
        "messages": final["messages"],
    }