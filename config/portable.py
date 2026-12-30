"""Put the shared instructions, the skills and, for Claude Code on request, two hooks in place for one agent."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = {
    "claude": ".claude/CLAUDE.md",
    "codex": ".codex/AGENTS.md",
    "gemini": ".gemini/GEMINI.md",
    "copilot": ".copilot/copilot-instructions.md",
    "generic": ".agent-workflow.md",
}
BEGIN = "<!-- agent-workflow:begin -->"
END = "<!-- agent-workflow:end -->"


def render(previous, host):
    parts = [(ROOT / name).read_text(encoding="utf-8").strip()
             for name in ("config/core.md", "config/continuity.md")]
    if host == "claude":
        parts.append("Facts about this machine:\n@~/.claude/machine.md")
    if any(not p or BEGIN in p or END in p for p in parts):
        raise ValueError("Invalid workflow source")
    block = BEGIN + "\n" + "\n\n".join(parts) + "\n" + END
    if BEGIN not in previous and END not in previous:
        return previous + ("\n\n" if previous else "") + block + "\n"
    if (previous.count(BEGIN) != 1 or previous.count(END) != 1
            or previous.index(BEGIN) >= previous.index(END)
            or BEGIN not in previous.splitlines() or END not in previous.splitlines()):
        raise ValueError("Ambiguous workflow markers. Existing instructions left untouched.")
    return previous.partition(BEGIN)[0] + block + previous.partition(END)[2]


def write_entry(path, text):
    # Replace the directory entry, never write through a symlink to the checkout.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(text.encode("utf-8"))
            f.close()
            if path.exists() and not path.is_symlink():
                tmp.chmod(stat.S_IMODE(path.stat().st_mode))
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def names(filename):
    rows = (ROOT / filename).read_text(encoding="utf-8").splitlines()
    if len(set(rows)) != len(rows) or any(not re.fullmatch("[a-z0-9][a-z0-9-]*", n) for n in rows):
        raise ValueError(f"Invalid or duplicate skill in {filename}")
    return rows


def skill_plan(directory):
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        raise ValueError(f"Refusing redirected or invalid skills directory {directory}")
    active = names("skills.txt")
    retired = names("config/retired-skills.txt")
    if set(active) & set(retired):
        raise ValueError("Active and retired skill lists overlap")
    for name in active + retired:
        src = ROOT / "skills" / name
        dst = directory / name
        if name in active and not (src / "SKILL.md").is_file():
            raise ValueError(f"Missing skill {src}")
        if dst.is_symlink() and os.readlink(dst) == str(src):
            if name in retired:
                yield "unlink", dst, src
        elif dst.is_symlink() or dst.exists():
            print(f"Keeping unmanaged skill {dst}", file=sys.stderr)
        elif name in active:
            yield "link", dst, src


HOOKS = {"Stop": "learn.py", "UserPromptSubmit": "corrections.py"}


def with_hooks(settings):
    """The two hooks, added to whatever is there, and never twice."""
    for event, script in HOOKS.items():
        command = f'python3 -I "{ROOT}/config/hooks/{script}" hook'
        groups = settings.setdefault("hooks", {}).setdefault(event, [])
        if not any(hook.get("command") == command for group in groups for hook in group.get("hooks", [])):
            groups.append({"hooks": [{"type": "command", "command": command, "timeout": 10}]})
    return settings


def install(host, preview, hooks=False):
    home = Path(os.environ.get("HOME", ""))
    if not home.is_absolute():
        raise ValueError("An absolute HOME is required")
    home = home.resolve()
    entry = home / ENTRIES[host]
    if host != "generic" and (home / ".config/agent-workflow/instructions/shared.md").exists():
        raise ValueError("This machine uses shared.md. Update the shared source instead.")
    if entry.parent.is_symlink():
        raise ValueError(f"Refusing redirected host directory {entry.parent}")
    if entry.is_symlink():
        if host != "claude" or os.readlink(entry) != str(ROOT / "config/claude/CLAUDE.md"):
            raise ValueError(f"Refusing to replace foreign link {entry}")
        old = ""  # Replace the legacy package link with a standalone rendered file.
    else:
        old = entry.read_bytes().decode("utf-8") if entry.exists() else ""
    new = render(old, host)
    plan = [] if host in ("generic", "copilot") else list(skill_plan(entry.parent / "skills"))
    if host not in ("generic", "copilot"):
        anchor = home / ".agent-workflow"
        if anchor.is_symlink() or anchor.exists():
            if anchor.resolve() != ROOT:
                print(f"Keeping {anchor}. Tool paths may refer to another checkout.", file=sys.stderr)
        else:
            plan.append(("link", anchor, ROOT))
    machine, settings = home / ".claude/machine.md", home / ".claude/settings.json"
    if hooks and settings.is_symlink():
        raise ValueError(f"Refusing to change a linked {settings}")
    had = settings.read_text(encoding="utf-8") if hooks and settings.exists() else ""
    wanted = json.dumps(with_hooks(json.loads(had or "{}")), indent=2, ensure_ascii=False) + "\n" if hooks else had
    print(f"{'Preview' if preview else 'Install'} {host}: {entry}")
    for action, path, src in plan:
        print(action, path)
        if not preview:
            if action == "link":
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(src, target_is_directory=True)
            else:
                path.unlink()
    blank = host == "claude" and not machine.exists() and not machine.is_symlink()
    if blank:
        print("write", machine, "(a blank page for facts about this machine)")
    if wanted != had:
        print("add 2 hooks to", settings)
    if preview:
        return
    entry.parent.mkdir(parents=True, exist_ok=True)
    if blank:
        shutil.copyfile(ROOT / "config/machine-template.md", machine)
    if wanted != had:
        if had:
            shutil.copy2(settings, settings.with_name(f"settings.json.bak-{time.strftime('%Y%m%d-%H%M%S')}"))
        write_entry(settings, wanted)
    if old != new:
        write_entry(entry, new)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=ENTRIES, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--hooks", action="store_true")
    args = parser.parse_args()
    if args.hooks and args.host != "claude":
        parser.error("--hooks is for --host=claude")
    try:
        install(args.host, args.dry_run, args.hooks)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Installation stopped. {exc}\n")
