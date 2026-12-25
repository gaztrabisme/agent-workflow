# learn.py: contract

One standard-library script, `config/hooks/learn.py`, run as `python3 -I`. It asks a working session to save before
its context is lost, and lets a lesson rise when it repeats across projects. It never calls a model, never edits a
project, and never uses the network. State lives in `$LEARN_HOME` (default `~/.claude/learning/`), outside every repo.

## `learn.py hook` (Claude Code `Stop` hook, JSON on stdin)

Prints one JSON object with `hookSpecificOutput.hookEventName` = `"Stop"` and `hookSpecificOutput.additionalContext`,
or prints nothing. Exit code is always 0. It never prints `decision`. It answers in under one second on a
100 MB transcript. Any fault (bad JSON, missing file, git error, unreadable state) prints nothing.

It fires only when all of these hold:

1. No `agent_id` in the input, `stop_hook_active` is not true, and no entry in `background_tasks` is still running.
2. The transcript has at least 2 typed human messages: `type` is `user`, `origin.kind` is `human`, not `isMeta`, not
   `isSidechain`. One-shot (`-p`) and worker sessions never fire.
3. `cwd` is inside a git repository's main checkout (not a linked worktree) that has `AGENTS.md`, `CLAUDE.md` or
   `wiki/active-work.md` at its root.
4. Context size is at or above `save_at_tokens` (default 300000; read from `$LEARN_HOME/config.json` if present).
   Context size is `input_tokens + cache_read_input_tokens + cache_creation_input_tokens` of the last main-chain
   assistant message.
5. The last save is over 60 minutes old. A save is the newest modification time of `wiki/active-work.md` and
   `AGENTS.md`. Never saved counts as old.
6. There is new work since that save: outside `wiki/active-work.md`, `wiki/log.md` and `AGENTS.md`, a file was
   committed after it or a tracked file has uncommitted changes. Committing the save itself is not new work.
7. It has not fired in this context segment. A segment ends when a later Stop in the same session sees a context
   below 80% of the size at which it fired. Replies with zero usage (local error notices) are not a context size.
8. It has fired fewer than 3 times today (local date) for this repository.

The fired marker is written before anything is printed. Two calls at the same moment give one fire.

The text says how long ago the last save was, tells the agent to run the `checkpoint` skill now and then carry on with
its work without asking the owner, and says that "no lesson" is a normal answer. If any lesson is due and has no stored proposal, it
names the keys.

## Ledger (`$LEARN_HOME/ledger.jsonl`)

- `learn.py list` prints one line per lesson: key, projects count, status, text.
- `learn.py add --key K --lesson TEXT --source owner-all|owner|tool|mistake [--project P] [--session S]` records one
  sighting. The project is the folder name of the main checkout holding the current folder; a given `--project` is
  cut to its last path part, so one project is never counted twice. The same key adds to the same lesson. The same project twice counts once. Prints `RECORDED`, or `DUE K`
  when the lesson has 2 different projects, or when the source is `owner-all` (the owner stated it for all work). `--help` explains the four sources.
- `learn.py due` prints the keys that are due and have not been applied or dropped.
- `learn.py drop --key K` closes a lesson; it is never due again.

`add` refuses (exit 2, reason on stderr, nothing written) a lesson that: is over 240 characters or more than one line;
contains a URL or an email address; names a credential path (`.ssh`, `.config/my-keys`, `.config/local-llm`,
`.omlx/settings.json`, `.private.`); commands the reader to push, publish, delete, download, disable, skip or bypass
something, or to ignore instructions. Command means the verb opens a sentence or clause, or follows "then", "and",
"always", "please", "should", "must", "can" or "may". A warning is accepted ("Never delete raw data before the backup is
checked", "The guard hook blocks a push from a worktree"). This is a coarse net; the owner's yes is the real guard. The key is lower-case words joined by hyphens, at most 40 characters.

## Raising a lesson

- `learn.py propose --key K --diff FILE [--repo PATH]` checks a unified diff against the agent-workflow repository
  (default: the one holding this script) and stores it in `$LEARN_HOME/proposals/K.diff`. Prints `PROPOSED K ID`, where
  ID is the first 8 hex digits of the diff's SHA-256, then the changed lines. `list` shows the lesson as `proposed`.
  It refuses (exit 2) when: the lesson is not due; the diff does not apply; it touches more than one file or any file
  other than `config/core.md`, `config/claude/machines/*.md` or `skills/*/SKILL.md`; it creates, deletes or
  renames a file; it raises the page's word count, machine pages included (a new fact replaces an old
  one); it changes anything under `## Hard limits`; or an added line breaks the `add` rules above.
- `learn.py apply --key K --id ID [--repo PATH]` is run only after the owner says yes to that ID. It refuses when the stored
  diff has another ID, so a later proposal cannot ride on an earlier yes. It checks the stored diff again by the same
  rules, refuses if the target file has uncommitted changes, applies it, commits that one path with the key in the
  message, and marks the lesson applied. Any refusal leaves the repository exactly as it was.

`learn.py --help` explains these steps in under 30 lines. Concurrent `add` calls lose nothing. The script stays under
400 lines.
