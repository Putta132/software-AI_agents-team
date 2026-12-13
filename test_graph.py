import os
from typing import TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

load_dotenv()

llm = ChatOpenAI(
    model="openai/gpt-oss-120b",
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY"),
)


class TeamState(TypedDict):
    task: str
    plan: str


def architect_node(state: TeamState) -> dict:
    print("-> Architect Agent is thinking...")
    res = llm.invoke(f"Create a short 3-step Python coding plan for: {state['task']}")
    return {"plan": res.content}


builder = StateGraph(TeamState)
builder.add_node("architect", architect_node)
builder.add_edge(START, "architect")
builder.add_edge("architect", END)

graph = builder.compile()
output = graph.invoke({"task": "Build a password strength checker in Python"})
print("\nPLAN:\n", output["plan"])