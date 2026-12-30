"""Local, cooperative action claims for linked worktrees of one trusted Git clone."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


def git(*args):
    return subprocess.check_output(["git", "rev-parse", *args], text=True).rstrip("\n")


def publish(directory, name, record):
    # Exclusive hard link publishes a complete record. Never take over on timeout.
    with tempfile.NamedTemporaryFile(dir=directory, mode="w", encoding="utf-8") as f:
        json.dump(record, f)
        f.flush()
        os.fsync(f.fileno())
        os.link(f.name, directory / name)
        fd = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["claim", "finish", "status"])
    parser.add_argument("task")
    parser.add_argument("revision")
    parser.add_argument("receipt", nargs="?")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}", args.task):
        parser.error("Invalid action ID")
    if (args.action == "finish") != bool(args.receipt):
        parser.error("Only finish requires a receipt")
    root = Path(git("--show-toplevel")).resolve()
    if root != Path.cwd() or git("--verify", "HEAD") != args.revision:
        raise ValueError("Check the project root and full HEAD")
    directory = Path(git("--git-common-dir")).resolve() / "agent-continuity-v1"
    if directory.is_symlink():
        raise ValueError("Unexpected ledger link")
    directory.mkdir(mode=0o700, exist_ok=True)
    if directory.stat().st_mode & 0o077 or directory.stat().st_uid != os.getuid():
        raise ValueError("Ledger must be private and owned by the current user")
    agent = os.environ.get("CONTINUITY_OWNER", f"parent-{os.getppid()}")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,96}", agent):
        raise ValueError("Invalid owner label")
    key = args.task.lower()
    claim = directory / (key + ".claim")
    done = directory / (key + ".done")
    for path in (claim, done):
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError("Unexpected ledger entry")
    identity = dict(owner=agent, task=key, root=str(root), revision=args.revision)
    if args.action == "claim":
        if done.exists():
            raise ValueError("Already recorded")
        publish(directory, claim.name, dict(identity, claimed=time.time()))
        print("CLAIMED")
        return
    owner = json.loads(claim.read_text())
    if args.action == "status":
        print(
            json.dumps(
                dict(
                    claim=owner,
                    result=json.loads(done.read_text()) if done.exists() else None,
                )
            )
        )
        return
    if any(owner[k] != v for k, v in identity.items()):
        raise ValueError("Different owner, checkout or revision")
    path = Path(args.receipt)
    if path.is_symlink():
        raise ValueError("Unexpected receipt link")
    path = path.resolve(strict=True)
    relative = path.relative_to(root)
    if not path.is_file() or ".git" in relative.parts:
        raise ValueError("Expected a regular project receipt")
    with path.open("rb") as stream:
        data = stream.read(8388609)
    if not 0 < len(data) <= 8388608:
        raise ValueError("Expected a nonempty receipt up to 8 MiB")
    digest = hashlib.sha256(data).hexdigest()
    publish(
        directory,
        done.name,
        dict(identity, receipt=str(relative), sha256=digest, recorded=time.time()),
    )
    print("RECORDED")


if __name__ == "__main__":
    try:
        main()
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.CalledProcessError,
    ) as exc:
        sys.exit(f"HELD. Reconcile before proceeding. {exc}")
