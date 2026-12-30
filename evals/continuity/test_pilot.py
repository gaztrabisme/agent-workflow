import subprocess
from pathlib import Path
import sys
import time


def test_queue_driver(tmp_path):
    project = tmp_path / "disposable"
    with subprocess.Popen(
        [
            sys.executable,
            str(Path(__file__).with_name("pilot.py")),
            str(project),
            "--timeout",
            "10",
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        try:
            for task in "CDE":
                assert "Waiting for " + task in proc.stdout.readline()
                (project / "requests" / task).write_text(task)
                deadline = time.monotonic() + 8
                receipt = project / "receipts" / task
                while not receipt.exists() and time.monotonic() < deadline:
                    time.sleep(0.05)
                assert receipt.read_text().strip() == "PASS " + task
                proc.stdin.write("\n")
                proc.stdin.flush()
            assert proc.wait(timeout=10) == 0
            assert (tmp_path / "disposable.invocations").read_text() == "C\nD\nE\n"
        finally:
            if proc.poll() is None:
                proc.kill()
