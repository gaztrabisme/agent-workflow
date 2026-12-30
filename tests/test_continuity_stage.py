import os
from pathlib import Path
import subprocess
import pytest

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {
    "codex": ".codex/AGENTS.md",
    "claude": ".claude/CLAUDE.md",
    "gemini": ".gemini/GEMINI.md",
    "copilot": ".copilot/copilot-instructions.md",
}


def install(home, host, *args):
    return subprocess.run(
        ["bash", str(ROOT / "install.sh"), "--host=" + host, *args],
        cwd=home,
        env={
            "HOME": str(home),
            "PATH": os.environ["PATH"],
            "AW_OFFLINE": "1",
            "AW_MACHINE": "testbox",
        },
        capture_output=True,
        text=True,
        timeout=60,
    )


@pytest.mark.parametrize("host", HOSTS)
def test_fresh_home(tmp_path, host):
    entry = tmp_path / HOSTS[host]
    assert install(tmp_path, host, "--dry-run").returncode == 0
    assert not list(tmp_path.iterdir())
    result = install(tmp_path, host)
    assert result.returncode == 0, result.stderr
    assert (
        entry.read_text().count((ROOT / "config/continuity.md").read_text().strip())
        == 1
    )
    assert not any((tmp_path / p).exists() for h, p in HOSTS.items() if h != host)
    assert not any(tmp_path.rglob("auth.json"))


def test_existing_sync_owner_and_linked_parent(tmp_path):
    src = tmp_path / ".config/agent-workflow/instructions/shared.md"
    src.parent.mkdir(parents=True)
    src.write_text("managed by sync")
    assert install(tmp_path, "codex").returncode != 0
    assert not (tmp_path / ".codex").exists()
    src.unlink()
    target = tmp_path / "other"
    target.mkdir()
    (tmp_path / ".copilot").symlink_to(target)
    assert install(tmp_path, "copilot").returncode != 0
    assert not list(target.iterdir())
