"""Install one client or synchronize the managed instructions of selected clients."""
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


def read_sources():
    parts = tuple(checked_text(ROOT / name).strip()
                  for name in ("config/core.md", "config/continuity.md"))
    if any(not p or BEGIN in p or END in p or re.search(r"^(<<<<<<<|=======|>>>>>>>)($| )", p, re.M) for p in parts):
        raise ValueError("Invalid workflow source")
    return parts


def render(previous, host, sources=None):
    parts = list(sources or read_sources())
    if host == "claude":
        parts.append("Facts about this machine:\n@~/.claude/machine.md")
    block = BEGIN + "\n" + "\n\n".join(parts) + "\n" + END
    if BEGIN not in previous and END not in previous:
        return previous + ("\n\n" if previous else "") + block + "\n"
    if (previous.count(BEGIN) != 1 or previous.count(END) != 1
            or previous.index(BEGIN) >= previous.index(END)
            or BEGIN not in previous.splitlines() or END not in previous.splitlines()):
        raise ValueError("Ambiguous workflow markers. Existing instructions left untouched.")
    return previous.partition(BEGIN)[0] + block + previous.partition(END)[2]


def write_entry(path, text, expected=None):
    # Replace the directory entry, never write through a symlink to the checkout.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(text.encode("utf-8"))
            f.close()
            if path.exists() and not path.is_symlink():
                tmp.chmod(stat.S_IMODE(path.stat().st_mode))
            if expected is not None and checked_text(path) != expected:
                raise ValueError(f"Concurrent edit to {path}. Retry after review.")
            os.replace(tmp, path)
            if expected is not None and checked_text(path) != text:
                raise ValueError(f"Concurrent edit after replacement of {path}")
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
    error = "Invalid Claude settings.json hook structure"
    if not isinstance(settings, dict) or not isinstance(settings.get("hooks", {}), dict):
        raise ValueError(error)
    for event, script in HOOKS.items():
        filename = str(ROOT / "config/hooks" / script)
        if any(c in filename for c in ('"', '$', '`', chr(92), chr(10), chr(13))):
            raise ValueError("Use a simple checkout path for Claude hooks")
        command = f'python3 -I "{filename}" hook'
        groups = settings.setdefault("hooks", {}).setdefault(event, [])
        if not isinstance(groups, list) or any(
            not isinstance(group, dict) or not isinstance(group.get("hooks", []), list)
            or any(not isinstance(hook, dict) for hook in group.get("hooks", []))
            for group in groups
        ):
            raise ValueError(error)
        if not any(hook.get("command") == command for group in groups for hook in group.get("hooks", [])):
            groups.append({"hooks": [{"type": "command", "command": command, "timeout": 10}]})
    return settings


def profile_home():
    home = Path(os.environ.get("HOME", ""))
    if not home.is_absolute():
        raise ValueError("An absolute HOME is required")
    return home.resolve()


def install(host, preview, hooks=False):
    home = profile_home()
    entry = home / ENTRIES[host]
    if host != "generic" and os.path.lexists(home / ".config/agent-workflow/instructions/shared.md"):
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


def checked_text(path):
    """Only sync regular, single-owner files in real directories."""
    if path.resolve(strict=True) != path:
        raise ValueError(f"Refusing redirected path {path}")
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
            or info.st_nlink != 1 or info.st_mode & 0o022 or info.st_size > 1024 * 1024):
        raise ValueError(f"Unsafe or oversized file {path}")
    text = path.read_bytes().decode("utf-8")
    if "\0" in text:
        raise ValueError(f"Unexpected binary content in {path}")
    return text


def sync_once(hosts, check, quiet=False):
    home = profile_home()
    if os.path.lexists(home / ".config/agent-workflow/instructions/shared.md"):
        raise ValueError("Another instruction manager owns this profile")
    sources = read_sources()
    changes = []
    for host in hosts:
        path = home / ENTRIES[host]
        old = checked_text(path)
        if BEGIN not in old or END not in old:
            raise ValueError(f"Install {host} first. No managed block in {path}")
        new = render(old, host, sources)
        if len(new.encode("utf-8")) > 1024 * 1024:
            raise ValueError(f"Oversized result for {host}")
        if old != new:
            changes.append((host, path, old, new))
    for host, path, old, new in changes:
        if not check:
            write_entry(path, new, expected=old)
        if not quiet:
            print("stale" if check else "updated", host, flush=True)
    return bool(changes)


def sync(hosts, mode, interval):
    if mode != "watch":
        changed = sync_once(hosts, mode == "check")
        if changed and mode == "check":
            raise SystemExit(1)
        return
    last_error = None
    while True:
        try:
            sync_once(hosts, False)
            if last_error:
                print("Instruction sync recovered", flush=True)
            last_error = None
        except (OSError, ValueError, RuntimeError) as exc:
            if str(exc) != last_error:
                print(f"Instruction sync held. {exc}", file=sys.stderr, flush=True)
            last_error = str(exc)
        time.sleep(interval)


def service(hosts, interval):
    """Print a per-user service definition. Registration is an explicit user action."""
    args = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--sync=watch",
            f"--interval={interval}", *(f"--host={host}" for host in hosts)]
    if sys.platform == "darwin":
        import plistlib
        job = {"Label": "org.agent-workflow.public-instructions", "ProgramArguments": args,
               "RunAtLoad": True, "KeepAlive": True, "ThrottleInterval": 30,
               "EnvironmentVariables": {"HOME": str(profile_home())}}
        sys.stdout.buffer.write(plistlib.dumps(job))
    elif sys.platform == "linux":
        # systemd expands specifiers and variables even without a shell.
        def quote(arg):
            if any(ord(c) < 32 for c in arg):
                raise ValueError("Control character in service argument")
            return '"' + arg.replace('\\', '\\\\').replace('"', '\\"').replace('%', '%%').replace('$', '$$') + '"'
        print("[Unit]\nDescription=Sync agent instructions\n\n[Service]")
        print("ExecStart=" + " ".join(map(quote, args)))
        print("Restart=on-failure\nRestartSec=30\n\n[Install]\nWantedBy=default.target")
    else:
        raise ValueError("Use --sync=watch on this platform")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=ENTRIES, action="append", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--hooks", action="store_true")
    parser.add_argument("--sync", choices=("check", "once", "watch", "service"))
    parser.add_argument("--interval", type=int, help="watch period in seconds (default 30)")
    args = parser.parse_args()
    if args.interval is not None and (args.sync not in ("watch", "service") or not 1 <= args.interval <= 86400):
        parser.error("Use --interval=1..86400 with watch or service")
    if args.sync:
        if args.hooks or args.dry_run or "generic" in args.host:
            parser.error("Sync needs installed clients. Use --sync=check for preview.")
    elif len(args.host) != 1 or (args.hooks and args.host != ["claude"]):
        parser.error("Install one host at a time. Only Claude supports hooks.")
    try:
        if args.sync:
            hosts = list(dict.fromkeys(args.host))
            if args.sync == "service":
                sync_once(hosts, True, quiet=True)
                service(hosts, args.interval or 30)
            else:
                sync(hosts, args.sync, args.interval or 30)
        else:
            install(args.host[0], args.dry_run, args.hooks)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Stopped. {exc}\n")
    except KeyboardInterrupt:
        parser.exit(130)
