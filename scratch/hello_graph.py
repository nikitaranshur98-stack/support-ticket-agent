from typing import TypedDict

class State(TypedDict):
    message: str
    steps: list[str]

def node_a(state: State) -> dict:
    return {"steps": state["steps"] + ["node_a ran"]}

def node_b(state: State) -> dict:
    return {"steps": state["steps"] + ["node_b ran"]}

from langgraph.graph import StateGraph, START, END

builder = StateGraph(State)
builder.add_node("a", node_a)
builder.add_node("b", node_b)

builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("b", END)

graph = builder.compile()

result = graph.invoke({"message": "hello", "steps": []})
print(result)

