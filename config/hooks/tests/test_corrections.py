"""corrections.py: which messages it speaks on, and which corrections it hands to the next agent."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parents[1]


def run(script, *args, home, data="", typed=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "CORRECTIONS"))} | {"LEARN_HOME": str(home)}
    env |= {"CORRECTIONS_TYPED": "1"} if typed else {}
    return subprocess.run([sys.executable, "-I", HOOKS / script, *args], input=data, capture_output=True, text=True, env=env, cwd=home)


def said(home, prompt, typed=True, **more):
    ran = run("corrections.py", "hook", home=home, data=json.dumps({"prompt": prompt, "cwd": str(home), **more}), typed=typed)
    assert ran.returncode == 0
    return json.loads(ran.stdout)["hookSpecificOutput"]["additionalContext"] if ran.stdout else ""


@pytest.mark.parametrize("prompt", ["use Y", "<system-reminder>x</system-reminder> use Y", "<pasted_content id=1>x</pasted_content> use Y", "/Users/x/shot.png this is wrong", "/checkpoint and from now on use Y"])
def test_speaks_on_his_messages(tmp_path, prompt):
    text = said(tmp_path, prompt)
    assert str(tmp_path / "AGENTS.md") in text and len(text.split()) <= 180


@pytest.mark.parametrize("prompt", ["<task-notification>x", "[SYSTEM NOTIFICATION - NOT USER INPUT] x", "/compact", "",
                                    '<system-reminder id="a1">Another session</system-reminder id="a1">', "<command-name>/x</command-name>"])
def test_silent_on_everything_else(tmp_path, prompt):
    assert said(tmp_path, prompt) == ""


def test_silent_for_helpers_programs_and_broken_input(tmp_path):
    assert said(tmp_path, "use Y", agent_id="a") == ""
    assert said(tmp_path, "use Y", typed=False) == ""
    broken = run("corrections.py", "hook", home=tmp_path, data="broken")
    assert (broken.returncode, broken.stdout) == (0, "")


def test_names_claude_md_when_it_is_the_only_page(tmp_path):
    (tmp_path / "CLAUDE.md").write_text("x")
    assert str(tmp_path / "CLAUDE.md") in said(tmp_path, "use Y")


def test_brief_has_the_newest_words_of_what_holds_everywhere(tmp_path):
    def add(key, text, source="owner-all"):
        assert run("learn.py", "add", "--key", key, "--lesson", text, "--source", source, "--project", "p", home=tmp_path).returncode == 0

    assert run("corrections.py", "brief", home=tmp_path).stdout.strip() == ""
    add("units", "Use inches.")
    add("units", "Use metres.")
    add("old", "Use tabs.")
    add("one-project", "Use red.", source="owner")
    run("learn.py", "drop", "--key", "old", home=tmp_path)
    text = run("corrections.py", "brief", home=tmp_path).stdout
    assert "(kept now: units)" in said(tmp_path, "use Y")
    assert "Use metres." in text and not any(gone in text for gone in ("inches", "tabs", "red"))


def test_a_worktree_shares_the_main_checkouts_corrections(tmp_path):
    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", tmp_path / "main", *args], check=True, capture_output=True)

    (tmp_path / "main").mkdir()
    git("init", "-q")
    page = tmp_path / "main" / "AGENTS.md"
    page.write_text("# Main\n")
    git("add", "-A")
    git("commit", "-qm", "start")
    git("worktree", "add", "-q", str(tmp_path / "tree"))
    page.write_text("# Main\n\n## Corrections from the owner\n\n- Use inches.\n\n## Else\n\n- Not this.\n")
    env = {k: v for k, v in os.environ.items() if k != "LEARN_HOME"} | {"LEARN_HOME": str(tmp_path), "CORRECTIONS_TYPED": "1"}

    def out(where, *args, data=""):
        return subprocess.run([sys.executable, "-I", HOOKS / "corrections.py", *args], input=data, capture_output=True, text=True, env=env, cwd=where).stdout

    assert "Use inches." in out(tmp_path / "tree", "brief") and "Not this" not in out(tmp_path / "tree", "brief")
    assert out(tmp_path / "main", "brief").strip() == ""  # its own page already has them
    assert str(page.resolve()) in out(tmp_path, "hook", data=json.dumps({"prompt": "use Y", "cwd": str(tmp_path / "tree")}))


def test_a_full_list_asks_to_merge(tmp_path):
    lines = "".join(f"- Rule {n}.\n" for n in range(20))
    (tmp_path / "AGENTS.md").write_text("## Corrections from the owner\n\n- One.\n")
    assert "merge or replace a line there" not in said(tmp_path, "use Y")
    (tmp_path / "AGENTS.md").write_text(f"## Corrections from the owner\n\n{lines}")
    assert "merge or replace a line there" in said(tmp_path, "use Y")
