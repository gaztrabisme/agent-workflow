"""Exercise generated scheduler arguments without registering any services."""

import os
import plistlib
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_service_preview(tmp_path):
    home = tmp_path / "new home"
    home.mkdir()
    repo = home / "trusted checkout"
    shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(".git", "*cache*"))

    def call(*args):
        return subprocess.run(
            [str(repo / "install.sh"), "--host=codex", *args],
            cwd=repo,
            env={"HOME": str(home), "PATH": os.environ["PATH"]},
            capture_output=True,
            timeout=15,
        )

    assert call("--sync=service").returncode != 0
    assert call().returncode == 0
    target = home / ".codex/AGENTS.md"
    installed = target.read_bytes()
    with (repo / "config/core.md").open("a") as f:
        f.write("\nAnother policy line.\n")
    result = call("--sync=service", "--interval=7")
    assert target.read_bytes() == installed
    if sys.platform == "darwin":
        assert result.returncode == 0
        service = plistlib.loads(result.stdout)
        assert service["EnvironmentVariables"]["HOME"] == str(home.resolve())
        assert service["ProgramArguments"][1:] == [
            "-I",
            "-B",
            str(repo.resolve() / "config/portable.py"),
            "--sync=watch",
            "--interval=7",
            "--host=codex",
        ]
        assert service["KeepAlive"] and service["RunAtLoad"]
    elif sys.platform == "linux":
        assert result.returncode == 0
        assert b"--sync=watch" in result.stdout and b"--interval=7" in result.stdout
        assert (
            b"--host=codex" in result.stdout and b"--host=claude" not in result.stdout
        )
    else:
        assert result.returncode != 0
    for flags in (
        ("--sync=once", "--hooks"),
        ("--sync=watch", "--interval=0"),
        ("--sync=once", "--dry-run"),
        ("--host=gemini",),
    ):
        assert call(*flags).returncode != 0
    assert target.read_bytes() == installed


@pytest.mark.parametrize(
    "fault", ["linked-source", "writable-target", "hardlink", "conflict"]
)
def test_unsafe_batch_stays_unchanged(tmp_path, fault):
    kit = tmp_path / "kit"
    shutil.copytree(ROOT, kit, ignore=shutil.ignore_patterns(".git", "*cache*"))
    env = {"HOME": str(tmp_path), "PATH": os.environ["PATH"]}

    def invoke(*args):
        return subprocess.run(
            [str(kit / "install.sh"), *args],
            cwd=kit,
            env=env,
            capture_output=True,
            timeout=15,
        )

    for host in ("codex", "gemini"):
        assert invoke("--host=" + host).returncode == 0
    a, b = tmp_path / ".codex/AGENTS.md", tmp_path / ".gemini/GEMINI.md"
    before = (a.read_bytes(), b.read_bytes())
    source = kit / "config/core.md"
    source.write_text(source.read_text() + "\nNew rules\n")
    if fault == "linked-source":
        source.rename(tmp_path / "other")
        source.symlink_to(tmp_path / "other")
    elif fault == "writable-target":
        b.chmod(0o666)
    elif fault == "hardlink":
        os.link(b, tmp_path / "other")
    else:
        source.write_text("<<<<<<< branch\nstale\n=======\nother\n>>>>>>> main\n")
    assert invoke("--sync=once", "--host=codex", "--host=gemini").returncode != 0
    assert before == (a.read_bytes(), b.read_bytes())
