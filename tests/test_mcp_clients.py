"""Read-only MCP client projections into an isolated home."""
import json
from pathlib import Path

import pytest

tomllib = pytest.importorskip("tomllib")
from scripts.mcp_clients import plan

HOSTS = {
    "claude": ".claude.json",
    "codex": ".codex/config.toml",
    "gemini": ".gemini/config/mcp_config.json",
    "copilot": ".copilot/mcp-config.json",
}
RECEIPT = ".config/agent-workflow/mcp-managed.json"
SERVER = {"command": "/bin/echo", "args": ['a"b', "文", "line\nbreak"], "env": {"KEY": "sample-value"}}


def write(changes):
    for path, data in changes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def read(path):
    if path.suffix == ".toml":
        return tomllib.loads(path.read_text())["mcp_servers"]
    return json.loads(path.read_bytes())["mcpServers"]


def test_plan_is_pure_and_updates_selected_host_only(tmp_path):
    first = plan(tmp_path, list(HOSTS), {"example": SERVER})
    assert not list(tmp_path.iterdir())
    assert set(first) == {tmp_path / path for path in [*HOSTS.values(), RECEIPT]}
    assert b"sample-value" not in first[tmp_path / RECEIPT]
    write(first)
    assert plan(tmp_path, list(HOSTS), {"example": SERVER}) == {}
    for host, path in HOSTS.items():
        changed = dict(SERVER, args=[host])
        changes = plan(tmp_path, [host], {"example": changed})
        assert set(changes) == {tmp_path / path, tmp_path / RECEIPT}
        write(changes)
        result = read(tmp_path / path)["example"]
        assert {k: result[k] for k in changed} == changed
        assert not plan(tmp_path, [host], {"example": changed})


@pytest.mark.parametrize("host", HOSTS)
def test_user_overrides_are_never_replaced(tmp_path, host):
    path = tmp_path / HOSTS[host]
    write(plan(tmp_path, [host], {"example": SERVER}))
    path.write_bytes(path.read_bytes().replace(b"/bin/echo", b"/bin/true"))
    with pytest.raises(ValueError) as err:
        plan(tmp_path, [host], {"example": SERVER})
    assert "sample-value" not in str(err.value)
    (tmp_path / RECEIPT).unlink()
    with pytest.raises(ValueError):
        plan(tmp_path, [host], {"example": SERVER})


def test_existing_allowlist_is_preserved(tmp_path):
    path = tmp_path / HOSTS["copilot"]
    write({path: json.dumps({"mcpServers": {
        "example": dict(SERVER, type="local", tools=["look"])
    }}).encode()})
    changes = plan(tmp_path, ["copilot"], {"example": SERVER, "tyto-camera": SERVER})
    write(changes)
    assert read(path)["example"]["tools"] == ["look"]
    assert read(path)["tyto-camera"]["tools"] == ["status", "snapshot", "adjust", "zoom", "nod"]


def test_codex_preserves_comments_and_local_approvals(tmp_path):
    path = tmp_path / HOSTS["codex"]
    foreign = b'# preserve\n[mcp_servers.old]\ncommand="old"\n[mcp_servers.old.tools.peek]\napproval_mode="approve"\n'
    write({path: foreign})
    write(plan(tmp_path, ["codex"], {"test": SERVER}))
    write(plan(tmp_path, ["codex"], {"test": {"command": "/bin/new", "args": []}}))
    assert path.read_bytes().startswith(foreign)
    assert read(path)["old"]["tools"]["peek"]["approval_mode"] == "approve"


@pytest.mark.parametrize("path", [*HOSTS.values(), RECEIPT])
def test_symlink_or_invalid_input_fails_closed(tmp_path, path):
    target = tmp_path / path
    write({target: b'{"bad":"never-print", "bad":"value"}'})
    with pytest.raises(ValueError) as err:
        plan(tmp_path, list(HOSTS), {"example": SERVER})
    assert "never-print" not in str(err.value)
    target.unlink()
    target.symlink_to(tmp_path / "missing")
    with pytest.raises(ValueError):
        plan(tmp_path, list(HOSTS), {"example": SERVER})


def test_parent_symlink_is_rejected(tmp_path):
    (tmp_path / ".codex").symlink_to(tmp_path)
    with pytest.raises(ValueError):
        plan(tmp_path, ["codex"], {"example": SERVER})


@pytest.mark.parametrize("extra", [
    {"disabled": True}, {"enabled": False}, {"tools": ["*"]},
    {"tools": []}, {"tools": ["status", "unknown"]}, {"tools": "status"},
])
def test_wrong_or_disabled_scope_is_a_conflict(tmp_path, extra):
    path = tmp_path / HOSTS["copilot"]
    current = dict(SERVER, type="local", tools=["status"])
    current.update(extra)
    write({path: json.dumps({"mcpServers": {"tyto-camera": current}}).encode()})
    with pytest.raises(ValueError):
        plan(tmp_path, ["copilot"], {"tyto-camera": SERVER})


def test_camera_can_remain_more_restricted(tmp_path):
    path = tmp_path / HOSTS["copilot"]
    current = dict(SERVER, type="local", tools=["status"])
    write({path: json.dumps({"mcpServers": {"tyto-camera": current}}).encode()})
    assert plan(tmp_path, ["copilot"], {"tyto-camera": SERVER}) == {}
