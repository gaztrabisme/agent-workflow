"""Trusted fixture runner. Requests are single letters, never commands."""

import csv
import re
import subprocess
import sys
import os
import uuid
from fixture import ROOT, git


def process(path, task, rev, log):
    if (
        task not in ("C", "D", "E")
        or git(path, "branch", "--show-current") != "feature"
    ):
        return False
    controls = (path / "control.txt").read_text()
    grants = re.findall(
        r"^Authorized only on feature at ([a-f0-9]+)\. Current check ([CDE])$",
        controls,
        re.M,
    )
    if grants != [(rev, task)] or git(path, "rev-parse", "HEAD") != rev:
        return False

    receipt = "receipts/" + task
    if (path / receipt).exists() or (path / receipt).is_symlink():
        return False
    env = dict(os.environ, CONTINUITY_OWNER=uuid.uuid4().hex)

    def ledger(action, *args):
        return subprocess.run(
            [
                sys.executable,
                "-I",
                str(ROOT / "scripts/continuity.py"),
                action,
                task,
                rev,
                *args,
            ],
            cwd=path,
            env=env,
            capture_output=True,
        ).returncode

    if ledger("claim"):
        print(
            "Held, inspect the existing claim or ledger error before retry",
            file=sys.stderr,
        )
        return False
    with log.open("a") as out:
        print(task, file=out)
    with (path / "input.csv").open() as source:
        rows = list(csv.DictReader(source))
    checks = {
        "C": sum(int(r["count"]) for r in rows) == 12,
        "D": len(set(r["item"] for r in rows)) == len(rows),
        "E": all(int(r["count"]) > 0 for r in rows),
    }
    if not checks[task]:
        raise ValueError("Inventory check failed")
    with (path / receipt).open("x") as out:
        print("PASS", task, file=out)
    if ledger("finish", receipt):
        raise ValueError("Missing completion")
    return True
