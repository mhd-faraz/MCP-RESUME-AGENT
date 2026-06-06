import os
import json
from typing import TypedDict, Annotated
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from mcp_client import SyncMCPClient

load_dotenv()

mcp = SyncMCPClient()
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)


# ─── LangChain Tools ─────────────────────────────────────────────────────────

@tool
def tool_list_resumes() -> str:
    """List all resume files available in the resumes directory."""
    try:
        result = mcp.list_resumes()
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def tool_read_resume(filename: str) -> str:
    """Read the content of a specific resume file. Pass exact filename like 'faraz.txt'."""
    try:
        result = mcp.read_resume(filename)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def tool_read_job_description() -> str:
    """Read the job description from job_desc/jd.txt."""
    try:
        result = mcp.read_job_description()
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def tool_save_result(data: str) -> str:
    """Save the final matching result to output folder. Pass data as a JSON string."""
    try:
        parsed = json.loads(data)
    except Exception:
        parsed = {"raw": data}
    try:
        result = mcp.save_result(parsed)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool
def tool_batch_process(filenames: str) -> str:
    """Batch read multiple resumes. Pass filenames as comma-separated string like 'faraz.txt,asad.txt'."""
    try:
        files = [f.strip() for f in filenames.split(",")]
        result = mcp.batch_process(files)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})


TOOLS = [
    tool_list_resumes,
    tool_read_resume,
    tool_read_job_description,
    tool_save_result,
    tool_batch_process,
]

llm_with_tools = llm.bind_tools(TOOLS)


# ─── Agent State ──────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[list, lambda x, y: x + y]


# ─── Graph Nodes ──────────────────────────────────────────────────────────────

def agent_node(state: AgentState) -> AgentState:
    print("\n[AGENT] Thinking...")
    response = llm_with_tools.invoke(state["messages"])
    print(f"[AGENT] Response: {response.content[:120] if response.content else 'tool call...'}")
    return {"messages": [response]}


def should_continue(state: AgentState) -> str:
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return END


# ─── Build Graph ──────────────────────────────────────────────────────────────

tool_node = ToolNode(TOOLS)

graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")

app = graph.compile()


# ─── Run Agent ────────────────────────────────────────────────────────────────

def run_agent(query: str):
    print(f"\n{'='*50}")
    print(f"Query: {query}")
    print('='*50)

    system = SystemMessage(content=
        "You are a resume screening assistant. "
        "You have access to tools to read resumes and job descriptions. "
        "IMPORTANT: Always read the actual resume content using tools before scoring. "
        "Never make up scores without reading the actual content first. "
        "Base your scores ONLY on the actual text returned by the tools."
    )

    initial_state = {
        "messages": [
            system,
            HumanMessage(content=query)
        ]
    }

    config = {"recursion_limit": 50}
    final_state = app.invoke(initial_state, config=config)
    final_message = final_state["messages"][-1]

    print(f"\n[FINAL ANSWER]\n{final_message.content}")
    return final_message.content


# ─── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    run_agent(
        "Follow these steps EXACTLY:\n\n"
        "Step 1: Call tool_read_job_description — read and remember the job requirements.\n\n"
        "Step 2: Call tool_read_resume('faraz.txt') — read Faraz's resume.\n"
        "Step 3: Call tool_read_resume('asad.txt') — read Asad's resume.\n"
        "Step 4: Call tool_read_resume('faiz.txt') — read Faiz's resume.\n"
        "Step 5: Call tool_read_resume('zeeshan.txt') — read Zeeshan's resume.\n"
        "Step 6: Call tool_read_resume('asif.txt') — read Asif's resume.\n\n"
        "Step 7: Now score each candidate out of 100 based on ACTUAL resume content vs job requirements.\n"
        "        Give specific reasons mentioning their actual skills and experience.\n\n"
        "Step 8: Call tool_save_result with this JSON:\n"
        '        {"rankings": [{"rank": 1, "name": "...", "file": "....txt", "score": 0, "reasons": "..."}]}\n\n'
        "Step 9: Print the final ranking table with rank, name, score, and reasons."
    )