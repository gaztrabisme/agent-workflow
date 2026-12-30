"""Check stdio initialization and tool discovery without invoking any tool."""
import asyncio
import json
import os
import signal

import mcp_clients as clients


async def inspect(row):
    child = await asyncio.create_subprocess_exec(
        row["command"], *row["args"], stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
        start_new_session=True, limit=4 * 1024 * 1024)

    async def rpc(method, params, number=None):
        message = {"jsonrpc": "2.0", "method": method, "params": params}
        if number is not None:
            message["id"] = number
        child.stdin.write(json.dumps(message).encode() + b"\n")
        await child.stdin.drain()
        if number is None:
            return
        for _ in range(128):
            line = await child.stdout.readline()
            if not line:
                raise ValueError("closed")
            response = json.loads(line, object_pairs_hook=clients._unique, parse_constant=clients._reject)
            if not isinstance(response, dict) or response.get("jsonrpc") != "2.0":
                raise ValueError("protocol")
            if response.get("id") == number and "method" not in response:
                return response["result"]
        raise ValueError("excess messages")

    try:
        async with asyncio.timeout(60):
            init = await rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                             "clientInfo": {"name": "registry-check", "version": "1"}}, 1)
            if not init.get("protocolVersion"):
                raise ValueError("handshake")
            await rpc("notifications/initialized", {})
            tools = (await rpc("tools/list", {}, 2))["tools"]
            if not isinstance(tools, list) or not tools or not all(
                    isinstance(t.get("name"), str) and t["name"] for t in tools):
                raise ValueError("empty tool list")
            return len(tools)
    finally:
        child.stdin.close()
        try:
            await asyncio.wait_for(child.wait(), 3)
        except TimeoutError:
            pass
        if child.returncode is None:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            await asyncio.wait_for(child.wait(), 3)


def probe(servers):
    async def run():
        slots = asyncio.Semaphore(3)

        async def check(name, row):
            async with slots:
                try:
                    count = await inspect(row)
                except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
                    print(f"{name}: failed ({type(error).__name__})", flush=True)
                    return False
                print(f"{name}: {count} tools on first page", flush=True)
                return True
        return all(await asyncio.gather(*(check(name, row) for name, row in servers.items())))

    return 0 if asyncio.run(run()) else 1
