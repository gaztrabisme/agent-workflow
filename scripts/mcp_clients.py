"""Plan stdio server registrations, leaving the actual writes to the installer."""
from __future__ import annotations

import hashlib
import json
import re
import stat
import tomllib
from pathlib import Path

FILES = {
    "claude": ".claude.json",
    "codex": ".codex/config.toml",
    "gemini": ".gemini/config/mcp_config.json",
    "copilot": ".copilot/mcp-config.json",
}
RECEIPT = ".config/agent-workflow/mcp-managed.json"


def _read(home, relative):
    path = home
    if home.is_symlink() or not home.is_dir():
        raise ValueError("Expected a real home directory")
    parts = Path(relative).parts
    for index, name in enumerate(parts):
        path = path / name
        try:
            info = path.lstat()
        except FileNotFoundError:
            return None
        if index < len(parts) - 1:
            if not stat.S_ISDIR(info.st_mode):
                raise ValueError(f"Unsafe parent directory for {relative}")
        elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f"Unsafe file for {relative}")
    return path.read_text(encoding="utf-8")


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def _reject(value):
    raise ValueError("Invalid JSON constant")


def _decode(text, relative):
    try:
        if relative == FILES["codex"]:
            return tomllib.loads(text)
        result = json.loads(text, object_pairs_hook=_unique, parse_constant=_reject)
        if not isinstance(result, dict):
            raise ValueError
        return result
    except (ValueError, RecursionError):
        raise ValueError(f"Malformed configuration in {relative}") from None


def _encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def _digest(entry):
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


def _receipt(home):
    raw = _read(home, RECEIPT)
    record = {} if raw is None else _decode(raw, RECEIPT)
    for host, hashes in record.items():
        if host not in FILES or not isinstance(hashes, dict) or any(
            not isinstance(h, str) or not re.fullmatch("[0-9a-f]{64}", h)
            for h in hashes.values()
        ):
            raise ValueError("Malformed MCP management record")
    return record


def _toml_block(name, entry):
    def quote(value):
        return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")

    lines = [
        f"[mcp_servers.{quote(name)}]",
        "command = " + quote(entry["command"]),
        "args = " + quote(entry["args"]),
    ]
    if entry.get("env"):
        lines.append("env = {" + ", ".join(
            f"{quote(k)} = {quote(v)}" for k, v in sorted(entry["env"].items())
        ) + "}")
    return "\n".join(lines) + "\n"


def _entry(host, name, server):
    entry = {"command": server["command"], "args": list(server.get("args", []))}
    if server.get("env"):
        entry["env"] = dict(server["env"])
    if host == "copilot":
        tools = ["status", "snapshot", "adjust", "zoom", "nod"] if name == "tyto-camera" else ["*"]
        entry.update(type="local", tools=tools)
    return entry


def _matches(host, existing, desired):
    # A preexisting command can have client-specific approvals and other
    # preferences. Leave these alone and never claim the entry for updates.
    if existing.get("enabled", True) is not True or existing.get("disabled", False) is not False:
        return False
    if host == "copilot":
        tools = existing.get("tools")
        if existing.get("type") != "local" or not isinstance(tools, list) or not tools:
            return False
        if any(not isinstance(t, str) or not t for t in tools):
            return False
        if "*" not in desired["tools"] and not set(tools).issubset(desired["tools"]):
            return False
    elif existing.get("type", "stdio") != "stdio":
        return False
    return (
        not {"url", "httpUrl", "serverUrl"} & existing.keys()
        and existing.get("command") == desired["command"]
        and existing.get("args", []) == desired["args"]
        and existing.get("env", {}) == desired.get("env", {})
    )


def plan(home: Path, hosts: list[str], servers: dict[str, dict]) -> dict[Path, bytes]:
    """Return changed client files and a hash-only ownership record, without writing."""
    record = _receipt(home)
    before = _encode(record)
    changes = {}
    for host in dict.fromkeys(hosts):
        relative = FILES[host]
        raw = _read(home, relative)
        doc = {} if raw is None else _decode(raw, relative)
        text = raw or ""
        entries = doc.setdefault("mcp_servers" if host == "codex" else "mcpServers", {})
        if not isinstance(entries, dict) or any(not isinstance(e, dict) for e in entries.values()):
            raise ValueError(f"Malformed server configuration in {relative}")
        changed = False
        for name, server in servers.items():
            new = _entry(host, name, server)
            old = entries.get(name)
            if old is not None:
                if _matches(host, old, new):
                    continue
                if record.get(host, {}).get(name) != _digest(old):
                    raise ValueError(f"Conflicting or locally edited {name} entry in {relative}")
            if host == "codex":
                block = _toml_block(name, new)
                if old is None:
                    text += ("\n" if text else "") + block
                else:
                    # Replace only a block we can reproduce exactly. A client may
                    # have reformatted or annotated it since the last install.
                    previous = _toml_block(name, old)
                    if text.count(previous) != 1:
                        raise ValueError(f"Locally reformatted {name} entry in {relative}")
                    text = text.replace(previous, block, 1)
            entries[name] = new
            record.setdefault(host, {})[name] = _digest(new)
            changed = True
        if changed:
            if host == "codex":
                if _decode(text, relative) != doc:
                    raise ValueError("Unable to preserve unrelated TOML values")
                changes[home / relative] = text.encode()
            else:
                changes[home / relative] = _encode(doc)
    if _encode(record) != before:
        changes[home / RECEIPT] = _encode(record)
    return changes
