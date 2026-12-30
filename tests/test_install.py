"""The installer, run as on a new machine: every file lives in a throwaway home folder."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = {"copilot": ".copilot/copilot-instructions.md", "codex": ".codex/AGENTS.md", "gemini": ".gemini/GEMINI.md", "claude": ".claude/CLAUDE.md", "generic": ".agent-workflow.md"}


def install(home, host, *flags):
    return subprocess.run(["bash", str(ROOT / "install.sh"), f"--host={host}", *flags], cwd=home, capture_output=True, text=True, timeout=60,
                          env={"HOME": str(home), "PATH": os.environ["PATH"]})


def snapshot(home):
    return {str(p.relative_to(home)): os.readlink(p) if p.is_symlink() else p.read_bytes() if p.is_file() else None for p in home.rglob("*")}


@pytest.mark.parametrize("host", ENTRY)
def test_new_machine_and_again(tmp_path, host):
    assert install(tmp_path, host).returncode == 0
    path = tmp_path / ENTRY[host]
    assert path.read_text().count((ROOT / "config/core.md").read_text().strip()) == 1
    assert path.read_text().count((ROOT / "config/continuity.md").read_text().strip()) == 1
    if host == "copilot":
        assert not (path.parent / "skills").exists()
    if host not in ("generic", "copilot"):
        for name in (ROOT / "skills.txt").read_text().split():
            assert (path.parent / "skills" / name / "SKILL.md").is_file()
    before = snapshot(tmp_path)
    assert install(tmp_path, host).returncode == 0
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("host", ENTRY)
def test_keeps_what_was_there(tmp_path, host):
    path = tmp_path / ENTRY[host]
    path.parent.mkdir(exist_ok=True)
    path.write_text("# Mine\nKeep this.\n")
    own = path.parent / "skills/checkpoint"
    own.mkdir(parents=True)
    (own / "SKILL.md").write_text("my own")
    assert install(tmp_path, host).returncode == 0
    assert path.read_text().startswith("# Mine\nKeep this.\n") and (own / "SKILL.md").read_text() == "my own"


@pytest.mark.parametrize("host", ENTRY)
def test_preview_changes_nothing(tmp_path, host):
    assert install(tmp_path, host, "--dry-run").returncode == 0
    assert not list(tmp_path.iterdir())


def test_hooks_are_added_once_and_run(tmp_path):
    settings, machine = tmp_path / ".claude/settings.json", tmp_path / ".claude/machine.md"
    settings.parent.mkdir()
    settings.write_text(json.dumps({"model": "x", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "true"}]}]}}))
    machine.write_text("Mine.")
    for _ in range(2):
        assert install(tmp_path, "claude", "--hooks").returncode == 0
    now = json.loads(settings.read_text())
    assert now["model"] == "x" and len(now["hooks"]["Stop"]) == 2 and len(now["hooks"]["UserPromptSubmit"]) == 1
    assert machine.read_text() == "Mine." and len(list(settings.parent.glob("settings.json.bak-*"))) == 1
    command = now["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"]
    ran = subprocess.run(command, shell=True, input=json.dumps({"prompt": "always use X", "cwd": str(tmp_path)}), capture_output=True, text=True,
                         env={"HOME": str(tmp_path), "PATH": os.environ["PATH"], "CLAUDE_CODE_SESSION_ATTENDED": "1"})
    assert ran.returncode == 0 and "Corrections from the owner" in ran.stdout


def test_replaces_the_link_an_earlier_version_left(tmp_path):
    (tmp_path / ".claude").mkdir()
    page = tmp_path / ".claude/CLAUDE.md"
    page.symlink_to(ROOT / "config/claude/CLAUDE.md")
    assert install(tmp_path, "claude").returncode == 0
    assert not page.is_symlink() and "Size it first" in page.read_text()


def test_broken_settings_stop_before_any_change(tmp_path):
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude/settings.json").write_text("{broken")
    before = snapshot(tmp_path)
    assert install(tmp_path, "claude", "--hooks").returncode != 0
    assert snapshot(tmp_path) == before


def test_links_in_the_docs_exist():
    for page in (ROOT / "README.md", ROOT / "config/core.md"):
        for name in re.findall(r"`((?:config|skills|tools)/[\w./-]+)`", page.read_text()):
            assert (ROOT / name).exists(), f"{page.name} names {name}"
    assert sys.version_info >= (3, 9)
