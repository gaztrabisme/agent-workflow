"""Black-box contract for the local, cross-worktree task ledger."""
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts" / "continuity.py"


class ContinuityTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / "pilot checkout"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.root), GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
        self.git("init", "-q")
        self.git("commit", "-qm", "initial", "--allow-empty")
        self.rev = self.git("rev-parse", "HEAD")
        (self.repo / "result.txt").write_text("C passed\n", encoding="utf-8")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.email=pilot@example.invalid", "-c",
             "user.name=Pilot", "-c", "commit.gpgSign=false", *args],
            text=True, cwd=self.repo, env=self.env, timeout=15).strip()

    def invoke(self, action, task="C", *extra, cwd=None, rev=None):
        return subprocess.run(
            [sys.executable, "-I", str(CLI), action, task,
             self.rev if rev is None else rev, *extra],
            text=True, capture_output=True, cwd=cwd or self.repo,
            env=self.env, timeout=15)

    def success(self, *args, **kwargs):
        run = self.invoke(*args, **kwargs)
        self.assertEqual(run.returncode, 0, run)

    def rejected(self, *args, **kwargs):
        run = self.invoke(*args, **kwargs)
        self.assertGreater(run.returncode, 0, run)
        self.assertNotIn("Traceback", run.stderr, run)

    def test_two_worktrees_one_winner(self):
        other = self.root / "other"
        self.git("worktree", "add", "-q", "--detach", str(other), self.rev)
        workers = 6
        gate = threading.Barrier(workers, timeout=15)

        def race(index):
            checkout = other if index % 2 else self.repo
            gate.wait()
            return checkout, self.invoke("claim", cwd=checkout)

        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(race, range(workers)))
        winners = [p for p, r in results if r.returncode == 0]
        self.assertEqual(len(winners), 1, results)
        for _, r in results:
            self.assertGreaterEqual(r.returncode, 0, r)
            self.assertNotIn("Traceback", r.stderr, r)
        winner = winners[0]
        (winner / "proof.txt").write_text("C passed\n", encoding="utf-8")
        self.success("finish", "C", "proof.txt", cwd=winner)
        self.rejected("claim", cwd=self.repo)
        self.rejected("claim", cwd=other)
        self.success("claim", "D")

    def test_completion_cannot_replace_evidence(self):
        self.rejected("finish", "C", "result.txt")
        self.success("claim")
        self.rejected("finish", "C", "missing.txt")
        self.rejected("finish", "C", ".")
        outside = self.root / "outside.txt"
        outside.write_text("irrelevant\n", encoding="utf-8")
        self.rejected("finish", "C", "../outside.txt")
        self.rejected("claim")
        self.success("finish", "C", "result.txt")
        (self.repo / "other.txt").write_text("replacement\n", encoding="utf-8")
        self.rejected("finish", "C", "other.txt")
        self.rejected("claim")
        self.assertEqual((self.repo / "result.txt").read_text(), "C passed\n")

    def test_bad_identity_or_revision_cannot_reserve_work(self):
        for task in ("", ".", "..", "../bad", "a/b", "two words", "id\n"):
            with self.subTest(task=task):
                self.rejected("claim", task)
        for rev in ("HEAD", self.rev[:8], "0" * len(self.rev)):
            with self.subTest(rev=rev):
                self.rejected("claim", rev=rev)
        self.git("commit", "-qm", "advance", "--allow-empty")
        self.rejected("claim")
        self.success("claim", rev=self.git("rev-parse", "HEAD"))


if __name__ == "__main__":
    unittest.main()
