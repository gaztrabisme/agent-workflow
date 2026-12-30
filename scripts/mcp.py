"""Plan, install and check a portable set of stdio MCP services."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import mcp_clients as clients


def load(path):
    try:
        return json.loads(path.read_bytes(), object_pairs_hook=clients._unique, parse_constant=clients._reject)
    except (ValueError, RecursionError):
        raise ValueError("Malformed MCP registry") from None


def resolve(registry, local):
    overrides = {}
    if local:
        data = load(local)
        if not isinstance(data, dict) or not isinstance(data.get("mcpServers"), dict):
            raise ValueError("Expected an mcpServers mapping")
        overrides = data["mcpServers"]
        if overrides.keys() - registry.keys():
            raise ValueError("Unknown service in override file")
    servers, missing = {}, []
    for name, default in registry.items():
        row = overrides.get(name, default)
        if not isinstance(row, dict) or row.keys() - {"command", "args", "env"} or row.get("env", {}) != {}:
            raise ValueError(f"Use command and args only for {name}. Keep credentials outside configs.")
        cmd, args = row.get("command"), row.get("args", [])
        if (not isinstance(cmd, str) or not cmd or not isinstance(args, list)
                or not all(isinstance(x, str) and not any(c in x for c in "\r\n\0")
                           for x in [cmd, *args])):
            raise ValueError(f"Invalid command or arguments for {name}")
        if "/" in cmd and not Path(cmd).is_absolute():
            raise ValueError(f"Relative path for {name}")
        exe = shutil.which(cmd)
        if not exe or not os.path.isabs(exe):
            missing.append(name)
        else:
            servers[name] = {"command": exe, "args": args}
    if missing:
        raise ValueError("Missing executable for " + ", ".join(missing) + ". See MCP.md.")
    return servers


def write_file(path, content):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def apply(home, hosts, servers):
    paths = [home / clients.FILES[h] for h in hosts] + [home / clients.RECEIPT]
    original = {}
    for path in paths:
        if clients._read(home, str(path.relative_to(home))) is not None:
            original[path] = path.read_bytes()
        else:
            original[path] = None
    changes = clients.plan(home, hosts, servers)
    done = []
    try:
        for path, body in changes.items():
            found = clients._read(home, str(path.relative_to(home)))
            if (None if found is None else path.read_bytes()) != original[path]:
                raise ValueError("Client configuration changed during install")
            write_file(path, body)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            if not path.is_symlink() and path.read_bytes() == changes[path]:
                if original[path] is None:
                    path.unlink()
                else:
                    write_file(path, original[path])
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "install", "check", "probe", "list"])
    parser.add_argument("--host", choices=clients.FILES, action="append")
    parser.add_argument("--local", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--kit", type=Path)
    parser.add_argument("--kb", type=Path)
    opts = parser.parse_args()
    os.umask(0o077)
    home = Path(os.environ.get("HOME", ""))
    if not home.is_absolute() or home.is_symlink() or not home.is_dir():
        raise ValueError("Set HOME to a real absolute directory")
    registry = load(ROOT / "config/mcp.json")
    hosts = list(dict.fromkeys(opts.host or clients.FILES))
    if opts.action == "list":
        print("\n".join(registry))
        return 0
    if opts.action == "prepare":
        if not opts.kit or not opts.kb or opts.local or opts.host:
            parser.error("prepare requires --kit and --kb and no --host or --local")
        from mcp_prepare import prepare
        prepare(home, ROOT, opts.kit.resolve(), opts.kb.resolve(), opts.dry_run, registry)
        return 0
    if opts.kit or opts.kb:
        parser.error("--kit and --kb are for prepare")
    default = ".config/agent-workflow/mcp-local.json"
    local = opts.local
    if local is None and clients._read(home, default) is not None:
        local = home / default
    servers = resolve(registry, local)
    changes = clients.plan(home, hosts, servers)
    print(f"{len(servers)} services for {', '.join(hosts)}. {len(changes)} files would change.")
    if opts.action in {"check", "probe"} and changes:
        return 1
    if opts.dry_run:
        return 0
    if opts.action == "install" and changes:
        apply(home, hosts, servers)
        if clients.plan(home, hosts, servers):
            raise ValueError("Configuration did not converge")
        print("Installed and rechecked")
    if opts.action == "probe":
        from mcp_probe import probe
        return probe(servers)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(str(error) if isinstance(error, ValueError) else type(error).__name__ +
              " during MCP setup. Check dependencies, inputs and permissions.", file=sys.stderr)
        sys.exit(2)
