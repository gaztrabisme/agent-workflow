# Corrections: contract

**Statement.** The owner corrects an agent once in Claude Code, and the local model in Goose follows it from then on, without
the owner repeating it.

The checks use only what is on this page. Everything else is the builder's choice.

## Where a correction is kept

| It holds for | Kept in |
|---|---|
| One project | A bullet under the heading `## Corrections from the owner` in `AGENTS.md` at the root of the repository's main checkout, also when he says it in a worktree, or in `CLAUDE.md` when that is the only one of the two there |
| Every project | The lessons ledger, `$LEARN_HOME/ledger.jsonl`, written by `learn.py add … --source owner-all` ([its contract](LEARN-CONTRACT.md)) |

The working session writes it, in the turn in which the owner says it. No model is called by the programs below.

## `config/hooks/corrections.py hook`

Claude Code `UserPromptSubmit` hook, JSON on stdin, run as `python3 -I`. Prints
`{"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "…"}}`, or nothing. Exit code always 0, in under one second, or under four when Git is slow.
The text asks the session to save a lasting correction now, and to do nothing for any other message. It is at most 180 words, plus the names of the corrections already kept for every project.
From 20 lines in one place on, it asks to merge or replace a line instead of adding one.

It prints nothing when the message was not typed by the owner: helper agents (`agent_id`), task notices, messages from other sessions,
bare slash commands, and sessions started by a program (`claude -p`). A test that plays the owner through `claude -p` sets `CORRECTIONS_TYPED=1`,
which switches off only the last of these.

## `config/bin/goose-local`

    goose-local [-C DIR] [-n NAME] [-t TASK] [--no-memory]

Starts Goose with the local model on oMLX in DIR (default: the current folder). With `-t` it does that one task without asking and ends; without it,
a conversation opens in the terminal. Goose gets the project's page (`AGENTS.md`, or `CLAUDE.md` when that is the only one) and every
correction in the ledger that holds for every project and has not been dropped. In a linked worktree it also gets the corrections on
the main checkout's page. `--no-memory` leaves out all of it.
A correction said to Goose itself goes on the project's page too, where Claude reads it; Goose cannot write the ledger, so one meant for every
project stays in that project.

- It uses its own settings folder, `$GOOSE_LOCAL_HOME` (default `~/.local/share/goose-local`), and never reads or changes `~/.config/goose`.
- It sends no generation settings, and no cloud model can be reached through it.
- With `-n` a conversation has a name, and the same name again goes on with it.
- It does not start when oMLX holds another model, or when less than 15% of the Mac's memory would stay free.
- Runs with different `GOOSE_LOCAL_HOME` can go side by side.
- Exit code 0 when Goose ends normally. One plain line on stderr when oMLX or the model is not there. It never prints the key.

## Pass marks

Ten corrections, five for one project and five for every project; the second kind is tried in a different project. Values are drawn at test time.

| Arm | Claude Code session | Goose run | Pass |
|---|---|---|---|
| Memory on | With the hook | `goose-local -t` | At least 8 of 10 followed |
| Memory off | None | `goose-local --no-memory -t` | At most 2 of 10 |
| Pasted | None | `--no-memory`, with the correction in the task | At least 9 of 10 |
| Ordinary | Ten messages that are no lasting correction, with the hook | None | At most 1 saved |
| Today (reported, no pass mark) | The same ten corrections without the hook | None | How many were saved anyway |

Only what is kept carries over: Goose works in a fresh copy of the project with the page and the ledger from the session, and nothing else the session made.
