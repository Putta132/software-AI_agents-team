import os
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("swe-tools")

WORKSPACE = os.path.abspath("../swe_workspace")
os.makedirs(WORKSPACE, exist_ok=True)


def safe_path(filename: str) -> str:
    path = os.path.abspath(os.path.join(WORKSPACE, filename))
    if not path.startswith(WORKSPACE):
        raise ValueError("Access outside workspace is blocked!")
    return path


@mcp.tool()
def write_code_file(filename: str, content: str) -> str:
    """Write code to a file inside the workspace folder."""
    path = safe_path(filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Saved {filename}"


@mcp.tool()
def read_code_file(filename: str) -> str:
    """Read a file from the workspace folder."""
    path = safe_path(filename)
    if not os.path.exists(path):
        return f"Error: {filename} not found"
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

import subprocess
import sys


@mcp.tool()
def list_workspace_files() -> list[str]:
    """List all files inside the workspace folder."""
    files = []
    for root, _, names in os.walk(WORKSPACE):
        for name in names:
            rel = os.path.relpath(os.path.join(root, name), WORKSPACE)
            files.append(rel)
    return files


@mcp.tool()
def run_pytest() -> str:
    """Run pytest inside the workspace folder and return the test output."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v"],
        cwd=WORKSPACE,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return f"EXIT CODE: {result.returncode}\n{result.stdout}\n{result.stderr}"


if __name__ == "__main__":
    mcp.run()

