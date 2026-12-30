"""Black-box checks for instruction sync. Never touch an installed checkout or a real profile."""

import os
from pathlib import Path
import shutil
import subprocess
import time

import pytest

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "claude": ".claude/CLAUDE.md",
    "codex": ".codex/AGENTS.md",
    "gemini": ".gemini/GEMINI.md",
    "copilot": ".copilot/copilot-instructions.md",
}
BEGIN = "<!-- agent-workflow:begin -->"
END = "<!-- agent-workflow:end -->"


@pytest.fixture
def sandbox(tmp_path):
    home = tmp_path / "new user"
    home.mkdir()
    kit = home / "workflow kit"
    shutil.copytree(ROOT, kit, ignore=shutil.ignore_patterns(".git", "*cache*", "*.pyc"))
    env = {"HOME": str(home), "PATH": os.environ["PATH"]}
    return home, kit, env


def command(kit, hosts, *flags):
    return [str(kit / "install.sh"), *flags, *("--host=" + host for host in hosts)]


def invoke(sandbox, hosts, *flags, ok=True):
    home, kit, env = sandbox
    result = subprocess.run(command(kit, hosts, *flags), cwd=home, env=env,
                            text=True, capture_output=True, timeout=15)
    assert (result.returncode == 0) == ok, result
    return result


def test_installed_policy(sandbox):
    home, _, _ = sandbox
    invoke(sandbox, ["codex"])
    text = (home / TARGETS["codex"]).read_text().lower()
    required = ("list_books", "read_chunk", "extra_queries", "root-cause-analysis",
                "provider", "quota", "decision", "recommend", "uncertainty", "permission")
    assert not [term for term in required if term not in text]
    assert "search the library's systems-thinking books" not in text


def test_check_is_read_only_and_once_preserves_host_boundaries(sandbox):
    home, kit, _ = sandbox
    original = {}
    for host, filename in TARGETS.items():
        invoke(sandbox, [host])
        path = home / filename
        original[host] = f"before {host}\r\n".encode() + path.read_bytes() + f"after {host}\r\n".encode()
        path.write_bytes(original[host])
    invoke(sandbox, TARGETS, "--sync=check")
    source = kit / "config/core.md"
    source.write_text(source.read_text() + "\nUnique shared addition.\n")
    invoke(sandbox, TARGETS, "--sync=check", ok=False)
    assert all((home / target).read_bytes() == original[h] for h, target in TARGETS.items())
    invoke(sandbox, ["claude", "codex"], "--sync=once")
    for h in ("gemini", "copilot"):
        assert (home / TARGETS[h]).read_bytes() == original[h]
    invoke(sandbox, TARGETS, "--sync=once")
    invoke(sandbox, TARGETS, "--sync=check")
    for host, filename in TARGETS.items():
        data = (home / filename).read_bytes()
        assert data.startswith(f"before {host}\r\n".encode())
        assert data.endswith(f"after {host}\r\n".encode())
        assert data.count(b"Unique shared addition.") == 1
        assert data.count(b"@~/.claude/machine.md") == int(host == "claude")
        assert data.count(BEGIN.encode()) == data.count(END.encode()) == 1


def test_watch_propagates_two_changes_and_recovers_from_an_invalid_source(sandbox):
    home, kit, env = sandbox
    for host in TARGETS:
        invoke(sandbox, [host])
    paths = [home / target for target in TARGETS.values()]
    with subprocess.Popen(command(kit, TARGETS, "--sync=watch", "--interval=1"),
                          cwd=home, env=env) as watcher:
        try:
            for name in ("core", "continuity"):
                src = kit / f"config/{name}.md"
                original = src.read_bytes()
                before = [p.read_bytes() for p in paths]
                src.write_bytes(b"")
                time.sleep(1.3)
                assert watcher.poll() is None
                assert [p.read_bytes() for p in paths] == before
                marker = f"Watch change to {name}."
                replacement = kit / "config/update.tmp"
                replacement.write_bytes(original + b"\n" + marker.encode() + b"\n")
                replacement.replace(src)
                deadline = time.monotonic() + 8
                while not all(marker in p.read_text() for p in paths):
                    assert watcher.poll() is None
                    assert time.monotonic() < deadline, name
                    time.sleep(0.1)
                assert all(p.read_text().count(marker) == 1 for p in paths)
        finally:
            if watcher.poll() is None:
                watcher.terminate()
                try:
                    watcher.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    watcher.kill()


@pytest.mark.parametrize("fault", ["missing", "unmanaged", "duplicate", "symlink", "blank", "reserved"])
def test_sync_never_adopts_or_overwrites_unsafe_state(sandbox, fault):
    home, kit, _ = sandbox
    invoke(sandbox, ["codex"])
    invoke(sandbox, ["codex"], "--sync=once")
    target = home / TARGETS["codex"]
    other = home / "unrelated"
    other.write_bytes(target.read_bytes())
    source = kit / "config/core.md"
    source.write_text(source.read_text() + "\nChanged source\n")
    if fault == "missing":
        target.unlink()
    elif fault == "unmanaged":
        target.write_text("Local notes only.\n")
    elif fault == "duplicate":
        target.write_text(target.read_text() + END + "\n")
    elif fault == "symlink":
        target.unlink()
        target.symlink_to(other)
    elif fault == "blank":
        source.write_text("   \n")
    else:
        source.write_text(BEGIN + "\n")
    before = target.read_bytes() if target.exists() else None
    saved = other.read_bytes()
    invoke(sandbox, ["codex"], "--sync=once", ok=False)
    assert (target.read_bytes() if target.exists() else None) == before
    assert target.is_symlink() == (fault == "symlink")
    assert other.read_bytes() == saved
