#!/usr/bin/env python3
"""Keep a correction at the moment the owner says it, so that the next agent has it.

  hook    Claude Code UserPromptSubmit hook: JSON on stdin, prints a request to save a lasting correction, or nothing.
  brief   Print what an agent that starts in this folder cannot see by itself: the corrections that hold in every
          project and, in a linked worktree, those on the main checkout's page.

Contract: CORRECTIONS-CONTRACT.md beside this script. The ledger belongs to learn.py.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

LEARN = Path(__file__).resolve().with_name("learn.py")
LEDGER = Path(os.environ.get("LEARN_HOME") or "~/.claude/learning").expanduser() / "ledger.jsonl"
HEADING = "## Corrections from the owner"
PAGES = ("AGENTS.md", "CLAUDE.md")
# Claude Code also sends task notices, other sessions' messages and commands through this hook.
WRAPPED = re.compile(r"\s*<system-reminder\b[^>]*>.*?</system-reminder[^>]*>", re.DOTALL)
NOT_TYPED = re.compile(r"\s*(?:$|/[\w:-]+\s*$|\[SYSTEM NOTIFICATION|<(?:task-notification|agent-message|cross-session|teammate-message|command-|local-command|bash-))")

REQUEST = """Look at every part of this message, also one item in a list or a remark in passing. Does any of it correct you or set a rule for \
how to work that should still hold after this task? Most messages have none: then do nothing and do not mention this. Leave out wishes about \
only the thing at hand, and what your instructions already say.
Save each one now in one plain line with his exact names and values, then carry on:
- By default for this project: a dated bullet under `{heading}` in {page} (add the heading if missing; replace a bullet it overrides).
- Only when he says it is for every project (never edit a global page): `python3 -I {learn} add --project {project} --source owner-all --key short-name --lesson "the line"`. \
Reuse the key of a line it overrides{keys}. If it refuses, reword as it says. "DUE" needs nothing now.
Tell him in a few words what you saved."""
FULL = 20  # lines in one place; a list nobody can read is not followed


def main_checkout(cwd: str) -> Path:
    """The repository's main checkout, whose page outlives a worktree; the folder itself outside Git or when Git is too slow."""
    try:
        ran = subprocess.run(["git", "-C", cwd, "worktree", "list", "--porcelain"], capture_output=True, text=True, timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        return Path(cwd)
    first = ran.stdout.split("\n\n")[0].splitlines()
    return Path(first[0].split(" ", 1)[1]) if ran.returncode == 0 and first and "bare" not in first else Path(cwd)


def page(folder: Path) -> Path:
    """The page every agent in this project reads: AGENTS.md, unless there is only a CLAUDE.md."""
    return folder / next((name for name in PAGES if (folder / name).is_file()), PAGES[0])


def on_page(path: Path) -> list[str]:
    """The lines under the heading, up to the next one."""
    text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    part = re.search(rf"^{HEADING}\s*$(.*?)(?=^#|\Z)", text, re.MULTILINE | re.DOTALL)
    return [line for line in part[1].splitlines() if line.strip()] if part else []


def request(call: dict) -> str | None:
    typed = os.environ.get("CLAUDE_CODE_SESSION_ATTENDED") == "1" or os.environ.get("CORRECTIONS_TYPED") == "1"
    if call.get("agent_id") or not typed or NOT_TYPED.match(WRAPPED.sub("", call["prompt"])):
        return None
    home, keys = main_checkout(call["cwd"]), ", ".join(everywhere())
    full = [name for name, count in ((str(page(home)), len(on_page(page(home)))), ("the list for every project", len(everywhere()))) if count >= FULL]
    more = f"\n{' and '.join(full)} already holds {FULL} or more: merge or replace a line there instead of adding one." if full else ""
    return REQUEST.format(heading=HEADING, page=page(home), learn=LEARN, project=shlex.quote(home.name), keys=f" (kept now: {keys})" if keys else "") + more


def hook() -> None:
    try:
        if text := request(json.load(sys.stdin)):
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}))
    except Exception:  # A hook must never hold up his message.
        pass


def everywhere() -> dict[str, str]:
    """The newest words of each correction that holds in every project and was not dropped."""
    kept: dict[str, str] = {}
    for line in LEDGER.read_text(encoding="utf-8").splitlines() if LEDGER.exists() else []:
        row = json.loads(line)
        if row.get("closed") == "dropped":
            kept.pop(row["key"], None)
        elif row.get("source") == "owner-all":
            kept[row["key"]] = row["lesson"]
    return kept


def brief(cwd: str) -> str:
    home, parts = main_checkout(cwd), []
    if lines := [f"- {line}" for line in everywhere().values()]:
        parts += ["Corrections from the owner that hold in every project. Follow them:", *lines]
    top = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False).stdout.strip()
    if top and Path(top).resolve() != home.resolve() and (lines := on_page(page(home))):
        parts += ["Corrections from the owner for this project. Follow them:", *lines]
    return "\n".join(parts)


if __name__ == "__main__":
    if sys.argv[1:] == ["hook"]:
        hook()
    elif sys.argv[1:] == ["brief"]:
        print(brief(os.getcwd()))
    else:
        sys.exit(__doc__)
