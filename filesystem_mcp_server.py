import os
import json
import asyncio
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Any

import aiofiles
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
RESUMES_DIR = BASE_DIR / "resumes"
JOB_DESC_DIR = BASE_DIR / "job_desc"
OUTPUT_DIR = BASE_DIR / "output"

watched_events = []


# ─── Watchdog Handler ────────────────────────────────────────────────────────

class ResumeWatcher(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            watched_events.append({
                "type": "new_file",
                "path": event.src_path,
                "timestamp": datetime.now().isoformat()
            })
            print(f"[WATCHER] New file detected: {event.src_path}")


# ─── Core File Tools ─────────────────────────────────────────────────────────

def list_resumes() -> dict:
    files = []
    for f in RESUMES_DIR.iterdir():
        if f.is_file() and f.suffix in [".pdf", ".txt", ".docx"]:
            files.append({
                "name": f.name,
                "path": str(f),
                "size_kb": round(f.stat().st_size / 1024, 2),
                "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            })
    return {"resumes": files, "count": len(files)}


def read_resume(filename: str) -> dict:
    path = RESUMES_DIR / filename
    if not path.exists():
        return {"error": f"File not found: {filename}"}
    
    if path.suffix == ".txt":
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    elif path.suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            content = "\n".join(p.extract_text() or "" for p in reader.pages)
        except Exception as e:
            return {"error": f"PDF read error: {str(e)}"}
    else:
        return {"error": "Unsupported file type. Use .txt or .pdf"}

    return {"filename": filename, "content": content, "chars": len(content)}


def read_job_description(filename: str = "jd.txt") -> dict:
    path = JOB_DESC_DIR / filename
    if not path.exists():
        return {"error": f"Job description not found: {filename}"}
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return {"filename": filename, "content": content}


def save_result(data: dict, filename: str = None) -> dict:
    if not filename:
        filename = f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    path = OUTPUT_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return {"saved": True, "path": str(path)}


def get_file_hash(filename: str) -> dict:
    path = RESUMES_DIR / filename
    if not path.exists():
        return {"error": "File not found"}
    with open(path, "rb") as f:
        file_hash = hashlib.md5(f.read()).hexdigest()
    return {"filename": filename, "md5": file_hash}


def watch_directory() -> dict:
    """MCP-specific: Start watching resumes/ for new files."""
    observer = Observer()
    handler = ResumeWatcher()
    observer.schedule(handler, str(RESUMES_DIR), recursive=False)
    observer.start()
    return {
        "status": "watching",
        "directory": str(RESUMES_DIR),
        "message": "Watching for new resumes. Check watched_events for updates."
    }


def batch_process(filenames: list) -> dict:
    """MCP-specific: Read multiple resumes at once."""
    results = []
    errors = []
    for fname in filenames:
        result = read_resume(fname)
        if "error" in result:
            errors.append({"file": fname, "error": result["error"]})
        else:
            results.append({
                "file": fname,
                "chars": result["chars"],
                "preview": result["content"][:200] + "..."
            })
    return {
        "processed": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors
    }


def list_watched_events() -> dict:
    return {"events": watched_events, "count": len(watched_events)}


# ─── JSON-RPC 2.0 Dispatcher ─────────────────────────────────────────────────

METHODS = {
    "list_resumes":        lambda p: list_resumes(),
    "read_resume":         lambda p: read_resume(p.get("filename", "")),
    "read_job_description":lambda p: read_job_description(p.get("filename", "jd.txt")),
    "save_result":         lambda p: save_result(p.get("data", {}), p.get("filename")),
    "get_file_hash":       lambda p: get_file_hash(p.get("filename", "")),
    "watch_directory":     lambda p: watch_directory(),
    "batch_process":       lambda p: batch_process(p.get("filenames", [])),
    "list_watched_events": lambda p: list_watched_events(),
    "discover":            lambda p: {
        "server": "filesystem-mcp-server",
        "version": "1.0.0",
        "methods": list(METHODS.keys())
    }
}


def handle_request(raw: str) -> str:
    try:
        req = json.loads(raw)
    except json.JSONDecodeError:
        return json.dumps({
            "jsonrpc": "2.0", "id": None,
            "error": {"code": -32700, "message": "Parse error"}
        })

    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params", {})

    if method not in METHODS:
        return json.dumps({
            "jsonrpc": "2.0", "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"}
        })

    try:
        result = METHODS[method](params)
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result})
    except Exception as e:
        return json.dumps({
            "jsonrpc": "2.0", "id": req_id,
            "error": {"code": -32000, "message": str(e)}
        })


# ─── Async TCP Server ─────────────────────────────────────────────────────────

async def handle_client(reader, writer):
    addr = writer.get_extra_info("peername")
    print(f"[SERVER] Client connected: {addr}")
    try:
        while True:
            data = await reader.readline()
            if not data:
                break
            raw = data.decode().strip()
            print(f"[SERVER] Request: {raw}")
            response = handle_request(raw)
            print(f"[SERVER] Response: {response}")
            writer.write((response + "\n").encode())
            await writer.drain()
    except asyncio.IncompleteReadError:
        pass
    finally:
        print(f"[SERVER] Client disconnected: {addr}")
        writer.close()


async def main():
    host, port = "127.0.0.1", 8765
    server = await asyncio.start_server(handle_client, host, port)
    print(f"""
╔══════════════════════════════════════════╗
║     Filesystem MCP Server v1.0.0         ║
║     JSON-RPC 2.0 | TCP {host}:{port}    ║
║     Resumes dir : {RESUMES_DIR}
║     Methods     : {len(METHODS)} available          ║
╚══════════════════════════════════════════╝
    """)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())