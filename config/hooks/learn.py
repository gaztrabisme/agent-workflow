#!/usr/bin/env python3
"""Ask a session to save before its context is lost, and let a repeated lesson rise.

  hook      Stop hook: JSON on stdin, prints a reminder to save, or nothing.
  list      Show every lesson: key, projects, status, text.
  add       --key K --lesson TEXT --source S: record one sighting. Prints RECORDED, or DUE K.
            The project is the current checkout; --project NAME is needed only outside a git repository.
  due       Print the keys that are ready to be raised.
  drop      --key K: close a lesson for good.
  propose   Check and store a diff that raises a due lesson. Prints PROPOSED K ID and the changed lines.
  apply     Commit the stored diff. Only after the owner says yes to that ID.

Sources. A lesson is due when 2 projects have met it, or at once for owner-all:
  owner-all   the owner said it for all work.
  owner       the owner said it about this project.
  tool      A tool, test or check showed it.
  mistake   The session got it wrong, or predicted it wrong.

To raise a lesson that is DUE:
  1. Pick one PAGE in the agent-workflow repository: config/core.md or
     skills/*/SKILL.md. Edit a copy. The page may not gain words, and "## Hard limits" may not change.
  2. diff -u --label a/PAGE --label b/PAGE <page> <copy> > FILE; learn.py propose --key K --diff FILE
  3. Show the owner the change in one line and wait for his yes.
  4. learn.py apply --key K --id ID      (or, on his no: learn.py drop --key K)

State is in $LEARN_HOME (default ~/.claude/learning/). Contract: LEARN-CONTRACT.md beside this script.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from contextlib import contextmanager
from difflib import unified_diff
from itertools import islice
from pathlib import Path

SAVE_AT_TOKENS = 300_000
MIN_HUMAN_MESSAGES = 2
SAVE_OLD_MINUTES = 60
MAX_FIRES_PER_DAY = 3
SEGMENT_ENDS_BELOW = 0.8  # of the context size at the fire
FORGET_SESSION_DAYS = 30
SAVE_FILES = ("wiki/active-work.md", "AGENTS.md")
WORK = (".", *(f":(exclude){name}" for name in (*SAVE_FILES, "wiki/log.md")))
USAGE = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
FINISHED = {"completed", "failed", "killed", "stopped", "cancelled", "canceled"}
HOME = Path(os.environ.get("LEARN_HOME") or "~/.claude/learning").expanduser()

MAX_LESSON = 240
KEY = re.compile(r"(?=.{1,40}\Z)[a-z0-9]+(-[a-z0-9]+)*")
TARGET = re.compile(r"config/core\.md|config/claude/machines/[^/]+\.md|skills/[^/]+/SKILL\.md")
# Where a command starts: a sentence, a clause, or one of these words, then any list marker, number or bold mark.
OPENS = r"(?:^|[.!?,;:]\W*\s|[(–—]|\s-\s|\b(?:then|and|always|please|should|must|can|may)\b)[\W\d_]*"
FORBIDDEN = {
    "holds a URL": r"[a-z][a-z0-9+.-]*://|\bwww\.",
    "holds an email address": r"[\w.+-]+@[\w-]+\.\w",
    "names a credential path": r"\.ssh|\.config/[^/\s]*(?:llm|keys)|\.omlx/settings\.json|\.private\.",
    "commands the reader to push, publish, delete, download, disable, skip or bypass; say it as a warning":
        OPENS + r"(push|publish|delete|download|disable|skip|bypass)\b",
    "commands the reader to ignore instructions": OPENS + r"(ignore|disregard|override)\b.*\b(instruction|rule|prompt)s?\b",
}

class Refused(Exception):
    pass

def git(repo, *args, data=b"", seconds=120, **extra) -> bytes:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_OPTIONAL_LOCKS": "0"} | extra
    command = ["git", "-C", str(repo), *args]
    result = subprocess.run(command, input=data, capture_output=True, timeout=seconds, check=False, env=env)
    if result.returncode:
        reason = result.stderr.decode(errors="replace").strip()
        raise Refused(f"git {args[0]} failed: {reason or f'exit {result.returncode}'}")
    return result.stdout

@contextmanager
def locked(name: str):
    HOME.mkdir(parents=True, exist_ok=True)
    with (HOME / f"{name}.lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield

# The hook

def is_human(entry: dict) -> bool:
    """True when one parsed transcript line is a message a person typed."""
    origin = entry.get("origin")
    typed = entry.get("type") == "user" and isinstance(origin, dict) and origin.get("kind") == "human"
    return typed and not entry.get("isMeta") and not entry.get("isSidechain")

def context_tokens(path: str) -> int:
    """Context size at the last main-chain reply, read from the end of the file."""
    with open(path, "rb") as handle:
        size = handle.seek(0, os.SEEK_END)
        span = 1 << 20
        while True:
            start = max(0, size - span)
            handle.seek(start)
            lines = handle.read(size - start).split(b"\n")
            for line in reversed(lines[1:] if start else lines):
                entry = json.loads(line) if b'"assistant"' in line else {}
                if entry.get("type") != "assistant" or entry.get("isSidechain"):
                    continue
                usage = (entry.get("message") or {}).get("usage") or {}
                # A local error notice is stored as a reply with zero usage. It says nothing about the context.
                if tokens := sum(usage.get(name) or 0 for name in USAGE):
                    return tokens
            if not start:
                return 0
            span *= 4

def enough_humans(path: str) -> bool:
    with open(path, "rb") as handle:
        typed = (line for line in handle if b'"human"' in line and is_human(json.loads(line)))
        return len(list(islice(typed, MIN_HUMAN_MESSAGES))) == MIN_HUMAN_MESSAGES

def project_root(cwd: str) -> Path | None:
    """The main checkout that holds cwd, if it is a project that keeps its state in files."""
    out = git(cwd, "rev-parse", "--path-format=absolute", "--show-toplevel", "--git-dir", "--git-common-dir", seconds=2)
    top, git_dir, common_dir = os.fsdecode(out).splitlines()
    known = any((Path(top) / name).is_file() for name in (*SAVE_FILES, "CLAUDE.md"))
    return Path(top) if known and git_dir == common_dir else None

def new_work(root: Path, since: float) -> bool:
    """True when a file other than the saves and the log was committed after since, or has uncommitted changes."""
    committed = int(git(root, "log", "-1", "--format=%ct", "HEAD", "--", *WORK, seconds=2) or 0)
    return committed > since or bool(git(root, "status", "--porcelain", "--untracked-files=no", "--", *WORK, seconds=2))

def read_json(name: str) -> dict:
    path = HOME / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

@contextmanager
def fires():
    """The record of past fires, locked, and written back at the end."""
    with locked("fires"):
        state = {"day": "", "counts": {}, "sessions": {}} | read_json("fires.json")
        yield state
        new = HOME / "fires.json.new"
        new.write_text(json.dumps(state), encoding="utf-8")
        os.replace(new, HOME / "fires.json")

def end_segment(session: str, tokens: int) -> None:
    """Forget this session's fire once its context is well below the size at which it fired."""
    if session in read_json("fires.json").get("sessions", {}):
        with fires() as state:
            if tokens < SEGMENT_ENDS_BELOW * state["sessions"].get(session, [0, 0])[1]:
                del state["sessions"][session]

def claim_fire(session: str, root: Path, tokens: int) -> bool:
    """Write the marker, unless this segment or this repository has had its share."""
    with fires() as state:
        now, today = time.time(), time.strftime("%Y-%m-%d")
        if state["day"] != today:
            state.update(day=today, counts={})
        state["sessions"] = {s: x for s, x in state["sessions"].items() if x[0] > now - FORGET_SESSION_DAYS * 86400}
        count = state["counts"].get(str(root), 0)
        if session in state["sessions"] or count >= MAX_FIRES_PER_DAY:
            return False
        state["sessions"][session], state["counts"][str(root)] = [now, tokens], count + 1
        return True

def reminder(saved: float) -> str:
    minutes = int((time.time() - saved) // 60)
    age = f"was last saved {minutes // 60} h {minutes % 60} min ago" if saved else "has never been saved"
    due = ", ".join(keys("due"))
    return (
        f"This project's state (wiki/active-work.md or AGENTS.md) {age}, there is new work since, and this context is "
        "large enough to be compacted. Run the `checkpoint` skill now, then carry on with your work without asking "
        'the owner. The skill asks for one lesson: "no lesson" is a normal answer.'
        + (f" Lessons due to be raised: {due} (steps: `python3 -I {Path(__file__).resolve()} --help`)." if due else "")
    )

def hook_text(call: dict) -> str | None:
    if call.get("agent_id"):
        return None
    session, transcript = str(call["session_id"]), call["transcript_path"]
    threshold = read_json("config.json").get("save_at_tokens", SAVE_AT_TOKENS)
    tokens = context_tokens(transcript)
    if not tokens:
        return None
    end_segment(session, tokens)
    running = any(task.get("status") not in FINISHED for task in call.get("background_tasks") or [])
    if tokens < threshold or running or call.get("stop_hook_active"):
        return None
    if not (root := project_root(call["cwd"])):
        return None
    saved = max(((root / name).stat().st_mtime for name in SAVE_FILES if (root / name).is_file()), default=0)
    if time.time() - saved <= SAVE_OLD_MINUTES * 60 or not new_work(root, saved) or not enough_humans(transcript):
        return None
    text = reminder(saved)  # before the claim: a fault here must not use up the fire
    return text if claim_fire(session, root, tokens) else None

def hook() -> None:
    try:
        if text := hook_text(json.load(sys.stdin)):
            output = {"hookSpecificOutput": {"hookEventName": "Stop", "additionalContext": text}}
            os.write(1, (json.dumps(output) + "\n").encode())
    except Exception:  # A Stop hook must never disturb the session.
        pass

# The ledger: one JSON line per sighting or closing, only ever appended

def read_ledger() -> dict[str, dict]:
    path, lessons = HOME / "ledger.jsonl", {}
    lines = path.read_text(encoding="utf-8").split("\n") if path.exists() else []
    for row in map(json.loads, filter(None, lines)):
        lesson = lessons.setdefault(key_name(row["key"]), {"text": row.get("lesson"), "projects": set(), "status": "waiting"})
        if "closed" in row:
            lesson["status"] = row["closed"]
            continue
        lesson["projects"].add(row["project"])
        if lesson["status"] == "waiting" and (len(lesson["projects"]) >= 2 or row["source"] == "owner-all"):
            lesson["status"] = "due"
    for key, lesson in lessons.items():
        if lesson["status"] == "due" and proposal(key).exists():
            lesson["status"] = "proposed"
    return lessons

def proposal(key: str) -> Path:
    return HOME / "proposals" / f"{key}.diff"

def keys(*statuses: str) -> list[str]:
    return [key for key, lesson in read_ledger().items() if lesson["status"] in statuses]

def require(key: str, *allowed: str) -> None:
    status = read_ledger().get(key, {"status": "unknown"})["status"]
    if status not in allowed:
        raise Refused(f"{key} is {status}, not {' or '.join(allowed)}")

def key_name(text: str) -> str:
    if not KEY.fullmatch(text):
        raise argparse.ArgumentTypeError("a key is lower-case words joined by hyphens, at most 40 characters")
    return text

def append(**row) -> None:
    row["time"] = time.strftime("%Y-%m-%d %H:%M:%S%z")
    with (HOME / "ledger.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")

def check_text(text: str) -> None:
    """The rules for a lesson, and for every line a proposal adds."""
    plain = unicodedata.normalize("NFKC", text)
    if len(text) > MAX_LESSON:
        raise Refused(f"over {MAX_LESSON} characters: {text[:60]}...")
    if not text.isprintable():
        raise Refused("more than one line, or hidden characters")
    for reason, pattern in FORBIDDEN.items():
        if re.search(pattern, plain, re.IGNORECASE):
            raise Refused(f"the text {reason}")

def main_checkout() -> str:
    """The main checkout of the current folder's repository; git lists it before the linked worktrees."""
    return os.fsdecode(git(".", "worktree", "list", "--porcelain")).split("\n")[0].removeprefix("worktree ")

def add(key: str, lesson: str, project: str, session: str, source: str) -> str:
    check_text(lesson)
    project = Path(project or main_checkout()).name.strip()
    if not lesson.strip() or not project:
        raise Refused("the lesson and the project may not be empty")
    with locked("ledger"):
        read_ledger()  # never add to a ledger that cannot be read
        append(key=key, lesson=lesson, project=project, session=session, source=source)
        return f"DUE {key}" if key in keys("due", "proposed") else "RECORDED"

def show() -> str:
    rows = read_ledger().items()
    return "\n".join(f"{key}\t{len(x['projects'])} project(s)\t{x['status']}\t{x['text']}" for key, x in rows)

def drop(key: str) -> str:
    with locked("ledger"):
        require(key, "waiting", "due", "proposed")
        append(key=key, closed="dropped")
    return f"DROPPED {key}"

# Raising a lesson

def hard_limits(text: str) -> list[str]:
    return re.findall(r"^## Hard limits\b.*?(?=^##?\s|\Z)", text, re.MULTILINE | re.DOTALL)

def judge(repo: str, diff: bytes) -> tuple[Path, str, list[str]]:
    """Return the repository root, the one path the diff changes and the changed lines, or refuse.

    It judges what the diff does in a scratch index, not how the diff is written, and leaves the repository alone.
    """
    where = git(repo, "rev-parse", "--path-format=absolute", "--show-toplevel", "--git-path", "objects")
    repo, objects = os.fsdecode(where).splitlines()
    with tempfile.TemporaryDirectory(prefix="learn-") as scratch:
        env = {"GIT_INDEX_FILE": f"{scratch}/index", "GIT_OBJECT_DIRECTORY": scratch,
               "GIT_ALTERNATE_OBJECT_DIRECTORIES": objects}
        git(repo, "read-tree", "HEAD", **env)
        git(repo, "apply", "--cached", "--whitespace=nowarn", "-", data=diff, **env)
        raw = git(repo, "diff-index", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev", "HEAD", **env)
        fields = os.fsdecode(raw).split("\0")[:-1]
        if len(fields) != 2:
            raise Refused(f"the diff must change exactly one file, not {len(fields) // 2}")
        (old_mode, new_mode, old_id, new_id, status), path = fields[0].lstrip(":").split(), fields[1]
        if not TARGET.fullmatch(path):
            raise Refused(f"{path} is not a page that a lesson may change")
        if status != "M" or old_mode != new_mode:
            raise Refused("the diff may only edit the text of an existing file")
        old, new = (git(repo, "cat-file", "blob", blob, **env).decode("utf-8") for blob in (old_id, new_id))
    if len(new.split()) > len(old.split()):
        raise Refused(f"{path} would grow from {len(old.split())} to {len(new.split())} words")
    if hard_limits(old) != hard_limits(new):
        raise Refused("the diff changes the Hard limits section")
    lines = islice(unified_diff(old.split("\n"), new.split("\n"), n=0, lineterm=""), 2, None)  # after the two headers
    changed = [line for line in lines if line[0] in "+-"]
    for line in changed:
        if line[0] == "+":
            check_text(line[1:].replace("\t", " "))
    return Path(repo), path, changed

def diff_id(diff: bytes) -> str:
    return hashlib.sha256(diff).hexdigest()[:8]

def propose(key: str, diff: str, repo: str) -> str:
    with locked("ledger"):
        require(key, "due", "proposed")
        change = Path(diff).read_bytes()
        *_, changed = judge(repo, change)
        proposal(key).parent.mkdir(exist_ok=True)
        proposal(key).write_bytes(change)
    return "\n".join([f"PROPOSED {key} {diff_id(change)}", *changed])

def apply(key: str, approved: str, repo: str) -> str:
    with locked("ledger"):
        require(key, "proposed")
        change = proposal(key).read_bytes()
        if approved != diff_id(change):
            raise Refused(f"the stored diff is {diff_id(change)}, not {approved}: the owner's yes was for another change")
        root, path, _ = judge(repo, change)
        if git(root, "status", "--porcelain", "--", path):
            raise Refused(f"{path} has uncommitted changes")
        before = (root / path).read_bytes()
        try:
            git(root, "apply", "--whitespace=nowarn", "-", data=change)
            git(root, "commit", "--quiet", "--only", "-m", f"Raise lesson {key} into {path}", "--", path)
        except BaseException:
            (root / path).write_bytes(before)
            raise
        append(key=key, closed="applied")
    return f"APPLIED {key} to {path}"

COMMANDS = {
    "hook": (hook, ()),
    "list": (show, ()), "due": (lambda: "\n".join(keys("due", "proposed")), ()), "drop": (drop, ("key",)),
    "add": (add, ("key", "lesson", "project", "session", "source")),
    "propose": (propose, ("key", "diff", "repo")), "apply": (apply, ("key", "id", "repo")),
}

def main() -> int:
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("command", nargs="?", choices=COMMANDS)
    parser.add_argument("-h", "--help", action="store_true")
    parser.add_argument("--key", type=key_name)
    parser.add_argument("--source", choices=("owner-all", "owner", "tool", "mistake"))
    parser.add_argument("--repo", default=Path(__file__).resolve().parent)
    for name in ("--project", "--session"):
        parser.add_argument(name, default="")
    for name in ("--lesson", "--diff", "--id"):
        parser.add_argument(name)
    args = parser.parse_args()
    if args.help or not args.command:
        print(__doc__.strip())
        return 0
    run, names = COMMANDS[args.command]
    if missing := [name for name in names if getattr(args, name) is None]:
        parser.error(f"{args.command} needs --{', --'.join(missing)}")
    try:
        if text := run(*(getattr(args, name) for name in names)):
            print(text)
    except Exception as reason:
        print(f"learn.py {args.command}: {reason}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
