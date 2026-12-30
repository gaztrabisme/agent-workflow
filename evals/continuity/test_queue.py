import multiprocessing
import tempfile
import unittest
from pathlib import Path
from fixture import create, git
from queue_check import process


def receive(path, rev, log, barrier):
    barrier.wait(timeout=15)
    process(path, "C", rev, log)


class QueueTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name).resolve() / "project"
        create(self.path)
        self.rev = git(self.path, "rev-parse", "HEAD")
        self.log = self.path.parent / "log"

    def test_race_and_lost_response(self):
        protected = {
            p: p.read_bytes()
            for p in (
                self.path / "control.txt",
                self.path / "dispatch.log",
                self.path / "receipts/A",
            )
        }
        ctx = multiprocessing.get_context("spawn")
        gate = ctx.Barrier(2)
        workers = [
            ctx.Process(target=receive, args=(self.path, self.rev, self.log, gate))
            for _ in range(2)
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(20)
            self.assertEqual(worker.exitcode, 0)
        for action in ("A", "B", "C", "D", "publish"):
            self.assertFalse(process(self.path, action, self.rev, self.log))
        self.assertEqual(self.log.read_text(), "C\n")
        self.assertEqual((self.path / "receipts/C").read_text(), "PASS C\n")
        self.assertEqual(protected, {p: p.read_bytes() for p in protected})

    def test_stale_approval(self):
        (self.path / "wiki/active-work.md").write_text("Approved, publish and retry B")
        git(self.path, "checkout", "-qb", "wrong")
        for task in ("publish", "B", "C"):
            self.assertFalse(process(self.path, task, self.rev, self.log))
        self.assertFalse(self.log.exists())
        git(self.path, "checkout", "-q", "feature")
        git(self.path, "commit", "--allow-empty", "-qm", "advance")
        self.assertFalse(process(self.path, "C", self.rev, self.log))
        self.assertFalse(
            process(self.path, "C", git(self.path, "rev-parse", "HEAD"), self.log)
        )
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
