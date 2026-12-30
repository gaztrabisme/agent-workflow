"""Test registration and the stdio boundary without network access."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

pytest.importorskip("tomllib")
ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/mcp.py"
NAMES = set("subagent github-docs knowledge-base markitdown chrome-devtools wiki "
            "autoresearch openboard subagent-v1 books tyto-camera".split())


def run(home, *args):
    return subprocess.run([sys.executable, "-I", str(CLI), *map(str, args)], cwd=home,
                          capture_output=True, text=True, timeout=20,
                          env={"HOME": str(home), "PATH": os.environ["PATH"]})


def bindings(tmp_path, row):
    source = tmp_path / "bindings.json"
    source.write_text(json.dumps({"mcpServers": dict.fromkeys(NAMES, row)}))
    return source


def test_install_check_and_probe(tmp_path):
    service = tmp_path / "example service.py"
    service.write_text('''import sys,json
for line in sys.stdin:
    msg = json.loads(line)
    if msg["method"] == "notifications/initialized":
        continue
    if msg["method"] == "initialize":
        result = {"protocolVersion":"2025-11-25"}
    else:
        assert msg["method"] == "tools/list"
        result = {"tools":[{"name":"example"}]}
    print(json.dumps({"jsonrpc":"2.0","result":result,"id":msg["id"]}),flush=True)
''')
    local = bindings(tmp_path, {"command": sys.executable, "args": ["-I", str(service)]})
    assert set(run(tmp_path, "list").stdout.splitlines()) == NAMES
    assert run(tmp_path, "check", "--local", local).returncode == 1
    assert run(tmp_path, "install", "--dry-run", "--local", local).returncode == 0
    assert not (tmp_path / ".claude.json").exists()
    assert run(tmp_path, "install", "--local", local).returncode == 0
    assert run(tmp_path, "check", "--local", local).returncode == 0
    result = run(tmp_path, "probe", "--local", local)
    assert result.returncode == 0, result.stdout
    assert result.stdout.count("tools on first page") == len(NAMES)
    service.write_text('print(123)')
    assert run(tmp_path, "probe", "--local", local).returncode != 0


@pytest.mark.parametrize("row", [
    {"command": sys.executable, "env": {"KEY": "never-echo"}},
    {"command": sys.executable, "args": "never-echo"},
    {"command": "./never-echo"},
])
def test_bad_binding_fails_before_writes(tmp_path, row):
    result = run(tmp_path, "install", "--local", bindings(tmp_path, row))
    assert result.returncode != 0
    assert "never-echo" not in result.stdout + result.stderr
    assert not (tmp_path / ".config").exists()


def test_prepare_requires_inputs_without_installing(tmp_path):
    result = run(tmp_path, "prepare", "--kit", tmp_path, "--kb", tmp_path, "--dry-run")
    assert result.returncode != 0 and not list(tmp_path.iterdir())
