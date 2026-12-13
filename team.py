import asyncio
import json
import os
import sys
from typing import TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from rag import retrieve_rules
from pydantic import BaseModel
from mcp_server import run_pytest, write_code_file
load_dotenv()

llm = ChatOpenAI(
    model="openai/gpt-oss-20b",
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY"),
    max_retries=5,
)


class TeamState(TypedDict, total=False):
    task: str
    rules: str
    plan: str
    code_files: dict[str, str]
    test_result: str
    passed: bool
    attempts: int


DEFAULT_TASK = (
    "Build a dark-navy mini landing page for PK Digital Agency (index.html and styles.css) "
    "featuring AI Agents, Cloud & DevOps, Performance Marketing, and tagline Think smart. Achieve Big., "
    "plus test_site.py that checks index.html exists and contains PK Digital Agency."
)


def architect_node(state: TeamState) -> dict:
    task = state.get("task") or DEFAULT_TASK
    print("\n[1] Architect Agent planning...")
    rules = retrieve_rules(task, top_k=2)
    prompt = (
        f"Task: {task}\n\n"
        f"Follow these coding rules:\n{rules}\n\n"
        "Give a short 3-step plan listing the exact module filename and test filename."
    )
    plan = llm.invoke(prompt).content
    return {"task": task, "rules": rules, "plan": plan, "attempts": 0}


def coder_node(state: TeamState) -> dict:
    attempt = state.get("attempts", 0) + 1
    task = state.get("task") or DEFAULT_TASK
    print(f"\n[2] Coder Agent writing code (Attempt {attempt})...")
    feedback = state.get("test_result", "")
    prompt = (
        f"Task: {task}\nPlan:\n{state.get('plan', '')}\n"
        f"Rules:\n{state.get('rules', '')}\n"
        f"Previous test feedback (if any):\n{feedback}\n\n"
        "Output EACH file using this exact format:\n"
        "===FILE: filename.ext===\n"
        "<file content here>\n"
        "===END===\n"
    )
    raw = llm.invoke(prompt).content
    code_files = {}
    for block in raw.split("===FILE:")[1:]:
        if "===" not in block:
            continue
        header, body = block.split("===", 1)
        content = body.lstrip("\r\n").split("===END===")[0].split("---END---")[0].strip()
        if content.endswith("```"):
            content = content.rsplit("```", 1)[0].strip()
        code_files[header.strip()] = content
    return {"code_files": code_files, "attempts": attempt}


async def run_mcp_qa(code_files: dict[str, str]) -> str:
    server_params = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for filename, content in code_files.items():
                await session.call_tool("write_code_file", {"filename": filename, "content": content})
            res = await session.call_tool("run_pytest", {})
            return res.content[0].text


def qa_node(state: TeamState) -> dict:
    print("\n[3] QA Agent saving files & running pytest...")
    for filename, content in state["code_files"].items():
        write_code_file(filename, content)
    test_result = run_pytest()
    passed = "EXIT CODE: 0" in test_result
    print("    QA Result:", "PASSED!" if passed else "FAILED - sending back to Coder")
    return {"test_result": test_result, "passed": passed}

def human_approval_node(state: TeamState) -> dict:
    print("\n[4] Human-in-the-Loop Review")
    files = list(state.get("code_files", {}).keys())
    passed = state.get("passed", False)
    print("Files created:", files)
    print("Tests passed:", passed)
    decision = interrupt(
        {
            "question": "Approve these files? (type 'approve' or 'reject')",
            "files": files,
            "tests_passed": passed,
            "test_result": state.get("test_result", ""),
        }
    )
    return {"test_result": f"HUMAN DECISION: {decision}\n\n{state.get('test_result', '')}"}
   


def should_retry(state: TeamState) -> str:
    if state["passed"] or state["attempts"] >= 3:
        return "human_approval"
    return "coder"


builder = StateGraph(TeamState)
builder.add_node("architect", architect_node)
builder.add_node("coder", coder_node)
builder.add_node("qa", qa_node)
builder.add_node("human_approval", human_approval_node)

builder.add_edge(START, "architect")
builder.add_edge("architect", "coder")
builder.add_edge("coder", "qa")
builder.add_conditional_edges("qa", should_retry, {"coder": "coder", "human_approval": "human_approval"})
builder.add_edge("human_approval", END)

graph = builder.compile()

if __name__ == "__main__":
    task = "Create a Python function check_password_strength(password: str) -> str with pytest unit tests."
    asyncio.run(graph.ainvoke({"task": task}))