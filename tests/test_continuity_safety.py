"""Regression tests for the cooperating machines' local ledger boundaries."""

from pathlib import Path
import subprocess
import sys
import os

CLI = Path(__file__).resolve().parents[1] / "scripts/continuity.py"


def test_ownership_and_containment(tmp_path):
    def git(*args):
        return subprocess.check_output(
            [
                "git",
                "-c",
                "user.name=test",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            cwd=tmp_path,
            text=True,
        ).strip()

    git("init", "-q")
    git("commit", "--allow-empty", "-qm", "initial")
    head = git("rev-parse", "HEAD")

    def run(action, *args, owner="one"):
        return subprocess.run(
            [sys.executable, "-I", str(CLI), action, "job", head, *args],
            env=dict(os.environ, CONTINUITY_OWNER=owner),
            cwd=tmp_path,
            capture_output=True,
        ).returncode

    ledger = tmp_path / ".git/agent-continuity-v1"
    ledger.mkdir()
    ledger.chmod(0o755)
    assert run("claim") != 0
    assert not list(ledger.iterdir())
    ledger.chmod(0o700)
    assert run("claim") == 0
    proof = tmp_path / "proof"
    proof.write_text("verified")
    assert run("finish", "proof", owner="two") != 0
    outside = tmp_path.parent / (tmp_path.name + "-outside")
    outside.write_text("outside")
    (tmp_path / "link").symlink_to(outside)
    for f in ("../" + outside.name, str(outside), "link"):
        assert run("finish", f) != 0
    proof.write_bytes(b"x" * 8388609)
    assert run("finish", "proof") != 0
    proof.write_text("verified")
    assert run("finish", "proof") == 0
    assert run("claim", owner="two") != 0
