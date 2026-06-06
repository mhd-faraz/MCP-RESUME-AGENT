import json
import asyncio
from typing import Any


class MCPClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 8765):
        self.host = host
        self.port = port
        self._id = 0

    def _next_id(self):
        self._id += 1
        return self._id

    async def call(self, method: str, params: dict = {}) -> Any:
        reader, writer = await asyncio.open_connection(self.host, self.port)
        request = {
            "jsonrpc": "2.0",
            "id": self._next_id(),
            "method": method,
            "params": params
        }
        writer.write((json.dumps(request) + "\n").encode())
        await writer.drain()
        raw = await reader.readline()
        writer.close()
        await writer.wait_closed()
        response = json.loads(raw.decode().strip())
        if "error" in response:
            raise Exception(f"MCP Error: {response['error']['message']}")
        return response["result"]

    async def discover(self):
        return await self.call("discover")

    async def list_resumes(self):
        return await self.call("list_resumes")

    async def read_resume(self, filename: str):
        return await self.call("read_resume", {"filename": filename})

    async def read_job_description(self, filename: str = "jd.txt"):
        return await self.call("read_job_description", {"filename": filename})

    async def save_result(self, data: dict, filename: str = None):
        params = {"data": data}
        if filename:
            params["filename"] = filename
        return await self.call("save_result", params)

    async def watch_directory(self):
        return await self.call("watch_directory")

    async def batch_process(self, filenames: list):
        return await self.call("batch_process", {"filenames": filenames})

    async def list_watched_events(self):
        return await self.call("list_watched_events")


# Sync wrapper — LangChain tools ke liye
class SyncMCPClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 8765):
        self.async_client = MCPClient(host, port)

    def _run(self, coro):
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, coro)
                    return future.result()
            return loop.run_until_complete(coro)
        except RuntimeError:
            return asyncio.run(coro)

    def discover(self):
        return self._run(self.async_client.discover())

    def list_resumes(self):
        return self._run(self.async_client.list_resumes())

    def read_resume(self, filename: str):
        return self._run(self.async_client.read_resume(filename))

    def read_job_description(self, filename: str = "jd.txt"):
        return self._run(self.async_client.read_job_description(filename))

    def save_result(self, data: dict, filename: str = None):
        return self._run(self.async_client.save_result(data, filename))

    def watch_directory(self):
        return self._run(self.async_client.watch_directory())

    def batch_process(self, filenames: list):
        return self._run(self.async_client.batch_process(filenames))

    def list_watched_events(self):
        return self._run(self.async_client.list_watched_events())