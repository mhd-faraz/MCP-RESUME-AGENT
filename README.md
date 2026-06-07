# 🤖 MCP Resume Matching Agent

A production-ready AI agent built with **LangGraph** + **custom MCP Server** that automatically matches resumes against job descriptions using LLM-powered analysis.

## 📌 Assignment Info

| Field | Details |
|-------|---------|
| Course | AI/LLM Engineering |
| Milestone | MCP Integration (Milestone 2) |
| Student | Mohammad Faraz |
| University | Chandigarh University |
| GitHub | [github.com/mhd-faraz](https://github.com/mhd-faraz) |

---

## 🏗️ Architecture Overview
┌─────────────────────────────────────────────────────┐
│                  LangGraph Agent                     │
│  ┌─────────┐    ┌──────────┐    ┌────────────────┐  │
│  │  Start  │───▶│  Agent   │───▶│  Tool Node     │  │
│  └─────────┘    │ (LLaMA)  │◀───│  (MCP Tools)   │  │
│                 └──────────┘    └────────────────┘  │
└─────────────────────────┬───────────────────────────┘
│ JSON-RPC 2.0
▼
┌─────────────────────────────────────────────────────┐
│            Filesystem MCP Server (TCP 8765)          │
│                                                      │
│  list_resumes │ read_resume │ batch_process          │
│  read_jd      │ save_result │ watch_directory        │
│  get_hash     │ list_events │ discover               │
└─────────────────────────┬───────────────────────────┘
│
┌───────────┼───────────┐
▼           ▼           ▼
resumes/     job_desc/    output/

---

## 📁 Project Structure
mcp-resume-agent/
├── resumes/                    # Resume files (.txt / .pdf)
│   ├── faraz.txt
│   ├── asad.txt
│   ├── faiz.txt
│   ├── zeeshan.txt
│   └── asif.txt
├── job_desc/                   # Job description files
│   └── jd.txt
├── output/                     # Agent results saved here
│   └── result_*.json
├── filesystem_mcp_server.py    # MCP Server — Part A
├── matching_agent.py           # LangGraph Agent — Part B
├── mcp_client.py               # JSON-RPC 2.0 MCP Client
├── test_mcp.py                 # Test scenarios
├── requirements.txt            # Python dependencies
├── .env                        # API keys (not committed)
└── README.md

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/mhd-faraz/mcp-resume-agent.git
cd mcp-resume-agent
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add API key

Create a `.env` file:

```bash
GROQ_API_KEY=gsk_your_groq_api_key_here
```

Get your free API key at: https://console.groq.com

---

## 🚀 How to Run

### Step 1 — Terminal 1: Start MCP Server

```bash
source venv/bin/activate
python3 filesystem_mcp_server.py
```

Expected output:
╔══════════════════════════════════════════╗
║     Filesystem MCP Server v1.0.0         ║
║     JSON-RPC 2.0 | TCP 127.0.0.1:8765   ║
║     Methods     : 9 available            ║
╚══════════════════════════════════════════╝

### Step 2 — Terminal 2: Run Tests

```bash
source venv/bin/activate
python3 test_mcp.py
```

Expected output:
Results: 9 passed, 0 failed

### Step 3 — Terminal 2: Run Agent

```bash
python3 matching_agent.py
```

Expected output:
RankNameScoreReasons1Asif90AI/ML, LangChain, LLM tools2Faraz80Full Stack, WebRTC, LLM3Asad70Backend, REST APIs, Django4Faiz60Frontend, React, UI5Zeeshan50DevOps — different focus

---

## 🔌 MCP Server — API Reference

### JSON-RPC 2.0 Interface

**Endpoint:** `TCP 127.0.0.1:8765`  
**Protocol:** JSON-RPC 2.0 (newline-delimited)

### Request Format

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "method_name",
  "params": {}
}
```

### Response Format

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {}
}
```

### Available Methods

| Method | Params | Description |
|--------|--------|-------------|
| `discover` | — | List all available methods |
| `list_resumes` | — | List all resume files with metadata |
| `read_resume` | `filename: str` | Read full content of a resume |
| `read_job_description` | `filename?: str` | Read job description |
| `save_result` | `data: dict, filename?: str` | Save results to output/ |
| `get_file_hash` | `filename: str` | Get MD5 hash of a file |
| `batch_process` | `filenames: list` | Read multiple resumes at once |
| `watch_directory` | — | Start watching resumes/ for new files |
| `list_watched_events` | — | Get list of watcher events |

### Example Call

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"list_resumes","params":{}}' | nc 127.0.0.1 8765
```

---

## 🧠 LangGraph Agent — State Machine
START
│
▼
[agent_node] ──── has tool_calls? ──── YES ──▶ [tool_node]
▲                                                │
│                                                │
└────────────────────────────────────────────────┘
│
NO (final answer)
│
▼
END

### Agent Workflow

Read Job Description (tool_read_job_description)
│
▼
Read Each Resume (tool_read_resume × 5)
│
▼
Analyze & Score (LLaMA 3.3-70B reasoning)
│
▼
Save Results (tool_save_result)
│
▼
Return Final Ranking


---

## 🧪 Test Scenarios

| # | Test | Method | Status |
|---|------|--------|--------|
| 1 | Server discovery | `discover` | ✅ PASS |
| 2 | List resumes | `list_resumes` | ✅ PASS |
| 3 | Read resume (Faraz) | `read_resume` | ✅ PASS |
| 4 | Read resume (Asif) | `read_resume` | ✅ PASS |
| 5 | Read job description | `read_job_description` | ✅ PASS |
| 6 | Batch process all 5 | `batch_process` | ✅ PASS |
| 7 | File hash check | `get_file_hash` | ✅ PASS |
| 8 | Watch directory | `watch_directory` | ✅ PASS |
| 9 | List watched events | `list_watched_events` | ✅ PASS |

**Result: 9/9 tests passed ✅**

---

## 📦 Dependencies

```txt
langchain==0.2.16
langchain-groq==0.1.9
langgraph==0.2.28
langchain-community==0.2.16
python-dotenv==1.0.1
jsonrpcserver==5.0.9
jsonrpcclient==4.0.3
aiofiles==23.2.1
watchdog==4.0.1
pydantic==2.8.2
pypdf==4.3.1
```

---

## 🔑 Key Concepts

**Model Context Protocol (MCP)** — A standardized protocol for exposing tools and resources to AI agents. Instead of hardcoded tool functions, MCP provides a discoverable, JSON-RPC 2.0 compliant interface that any agent can connect to.

**LangGraph** — A framework for building stateful, multi-step AI agents using a graph-based state machine. Each node in the graph is a function; edges define the flow.

**ReAct Loop** — The agent follows Reasoning + Acting pattern: think → call tool → observe result → think again → repeat until done.

---

## 👨‍💻 Author

**Mohammad Faraz**  
B.Tech Computer Science — Chandigarh University (2025)  
📧 rfaraz5678@gmail.com  
🔗 [LinkedIn](https://linkedin.com/in/mohammad-faraz-a27176223)  
🐙 [GitHub](https://github.com/mhd-faraz)  
🌐 [Portfolio](https://faraz-portfolio-ivvo-xi.vercel.app)