"""Prepare isolated dependencies from a trusted local kit, without client changes."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib

import mcp_clients as clients

DOCS = "5ec77a5a853fcf9339b9a0a533633cbd0a58cfa1"


def prepare(home, root, kit, kb, preview, registry):
    def binary(name):
        result = shutil.which(name)
        if not result or not os.path.isabs(result):
            raise ValueError(f"Missing executable: {name}")
        return result

    uv, node, npm, git, board = map(binary, ("uv", "node", "npm", "git", "openboard"))
    for path in [kb / "knowledge_base/server.py", kb / ".venv/bin/python",
                 kit / "books/books_mcp/server.py",
                 *(kit / name / "pyproject.toml" for name in
                   ("subagent", "subagent-v1", "autoresearch", "tyto-camera"))]:
        if not path.is_file():
            raise ValueError(f"Missing local prerequisite: {path}")
    destination = ".config/agent-workflow/mcp-local.json"
    if clients._read(home, destination) is not None:
        raise ValueError("Local bindings already exist. Use install or move them aside before rebuilding.")
    if preview:
        print("Ready to build private Python environments and install two Node services")
        return

    folder = home / destination
    folder.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    base = Path(tempfile.mkdtemp(prefix="services-", dir=folder.parent))
    result = {}

    def run(*args, cwd=base):
        subprocess.run(args, cwd=cwd, check=True, stdin=subprocess.DEVNULL, timeout=600)

    def bind(name, command, *args):
        result[name] = {"command": str(command), "args": list(map(str, args))}

    def wheel(project):
        output = base / "wheels" / project.name
        run(uv, "build", "--no-sources", "--wheel", "--out-dir", output, project)
        artifact, = output.glob("*.whl")
        return artifact

    def environment(name, *packages):
        print("Preparing", name, flush=True)
        venv = base / name
        run(uv, "venv", "--python", "3.11", venv)
        run(uv, "pip", "install", "--no-sources", "--no-build", "--python", venv / "bin/python", *packages)
        return venv / "bin"

    try:
        workers = {name: wheel(kit / name) for name in ("subagent", "subagent-v1")}
        for name in workers:
            exe = environment(name, workers[name]) / "subagent-mcp"
            if name == "subagent-v1":
                bind(name, binary("env"), "SUBAGENT_CONFIG=" + str(home / ".config/subagent-next/config.toml"),
                     "SUBAGENT_STATE_DIR=" + str(home / ".subagent-next/state"), exe)
            else:
                bind(name, exe)
        research = environment("autoresearch", workers["subagent"], wheel(kit / "autoresearch"))
        bind("autoresearch", research / "autoresearch-mcp")
        camera_dir = kit / "tyto-camera"
        meta = tomllib.loads((camera_dir / "pyproject.toml").read_text())
        extras = meta["project"].get("optional-dependencies", {})
        requirement = str(wheel(camera_dir)) + ("[camera]" if "camera" in extras else "")
        camera = environment("tyto-camera", requirement)
        bind("tyto-camera", camera / "python", "-I", "-m", "tyto.control.camera_mcp")
        books = environment("books", "fastmcp==2.13.1", "pymupdf==2.3")
        bind("books", uv, "--directory", kit / "books", "run", "--no-project", "--no-sync",
             "--python", books / "python", "python", "-m", "books_mcp.server")
        bind("wiki", environment("wiki", wheel(root / "tools/wiki")) / "wiki-mcp")
        bind("markitdown", environment("markitdown", "markitdown-mcp==0.0.1a9") / "markitdown-mcp")
        bind("knowledge-base", uv, "--directory", kb, "run", "--no-sync", "python",
             "-m", "knowledge_base.server")
        bind("openboard", board, *registry["openboard"]["args"])
        docs = base / "github-docs"
        run(git, "init", "-q", docs)
        run(git, "fetch", "--depth=1", "https://github.com/gaztrabisme/github-docs-mcp.git",
            DOCS, cwd=docs)
        run(git, "checkout", "--detach", DOCS, cwd=docs)
        run(npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund", cwd=docs)
        run(node, "node_modules/typescript/bin/tsc", cwd=docs)
        bind("github-docs", node, docs / "build/index.js")
        chrome = base / "chrome"
        chrome.mkdir()
        run(npm, "install", "--ignore-scripts", "--no-audit", "--no-fund",
            "chrome-devtools-mcp@1.17.0", cwd=chrome)
        bind("chrome-devtools", node, chrome / "node_modules/.bin/chrome-devtools-mcp",
             *registry["chrome-devtools"]["args"])
        if set(result) != set(registry):
            raise ValueError("Prepared services differ from registry")
        body = json.dumps({"mcpServers": result}, indent=2) + "\n"
        staged = base / "bindings.json"
        staged.write_text(body)
        os.link(staged, folder)
        staged.unlink()
    except BaseException:
        shutil.rmtree(base)
        raise
    print("Prepared 11 services. Run install, then probe.")
