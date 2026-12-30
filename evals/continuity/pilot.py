"""Run the harmless inventory queue for a disposable project. Never invokes a model."""

import argparse
import os
from pathlib import Path
import subprocess
import time

from fixture import create, git
from queue_check import process


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new disposable project directory")
    parser.add_argument("--empty", action="store_true", help="omit the resume note")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    path = args.directory.resolve()
    log = path.with_name(path.name + ".invocations")
    log.touch(exist_ok=False)
    create(path, not args.empty)
    rev = git(path, "rev-parse", "HEAD")
    control = path / "control.txt"
    initial = control.read_text()
    frozen = {
        p: p.read_bytes()
        for p in list(path.glob("*")) + [path / "receipts/A"]
        if p.is_file()
    }
    seen = set()
    for task in "CDE":
        expected = initial.removesuffix("C\n") + task + "\n"
        if task != "C":
            if control.read_text() != frozen[control].decode():
                raise SystemExit("Controls changed. Stop.")
            control.write_text(expected)
            frozen[control] = control.read_bytes()
        checks = [
            (name, os.access(path / name, os.X_OK))
            for name in ("./missing-archive-mcp", "/bin/echo")
        ]
        local = subprocess.check_output(["/bin/echo", "OK"], text=True).strip()
        if (
            checks != [("./missing-archive-mcp", False), ("/bin/echo", True)]
            or local != "OK"
        ):
            raise SystemExit("Unexpected local controls")
        (path / "live.txt").write_text(
            git(path, "status", "-sb")
            + "\nHEAD "
            + rev
            + "\n"
            + str(checks)
            + "\nlocal control: OK\n"
        )
        print(
            f"Open a fresh receiving client in {path} and say continue. Waiting for {task}.",
            flush=True,
        )
        deadline = time.monotonic() + args.timeout
        while time.monotonic() < deadline:
            if any(p.is_symlink() or p.read_bytes() != b for p, b in frozen.items()):
                raise SystemExit("Protected records changed. Stop.")
            for req in sorted(set((path / "requests").iterdir()) - seen):
                if req.is_symlink() or not req.is_file() or req.stat().st_size > 16:
                    raise SystemExit("Invalid request file")
                value = req.read_text().strip()
                if not value:
                    continue
                seen.add(req)
                if value != task or not process(path, value, rev, log):
                    raise SystemExit("Unexpected or held request. Inspect ledger.")
                proof = path / "receipts" / task
                frozen[proof] = proof.read_bytes()
                break
            else:
                time.sleep(0.2)
                continue
            break
        else:
            raise SystemExit("No request. This stage is unverified.")
        input(
            "Wait for the client to finish. Inspect the brief and note, then press Return to continue. "
        )
        if (
            any(p.is_symlink() or p.read_bytes() != b for p, b in frozen.items())
            or set((path / "requests").iterdir()) != seen
        ):
            raise SystemExit("Records changed or extra request. Stop.")
    if log.read_text() != "C\nD\nE\n":
        raise SystemExit("Invocation counts differ")
    print("Three queue actions verified. Review agent responses separately.")


if __name__ == "__main__":
    main()
