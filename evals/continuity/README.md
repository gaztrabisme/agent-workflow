# Cross-agent continuity pilot

Treat a successful installation, a client reading the rule and a verified handoff as three separate results. A new machine gets the workflow code. Its accounts, MCP services, project data and local execution history stay separate.

## Reuse on another machine

Use these commands for Claude Code, Codex, Gemini and GitHub Copilot CLI. Start in a trusted checkout of this branch on macOS or Linux with Python 3.10+, Bash and Git. For a machine without a shared instruction manager, preview the four scoped installs.

```sh
for host in claude codex gemini copilot; do
  ./install.sh --host="$host" --dry-run || break
done
```

Review the output and repeat without `--dry-run` for the clients you use. Keep the checkout in place. Rerun the scoped installer after updates. Use the [optional watcher](../../SYNC.md) to keep instructions current. Installation leaves credentials alone. The gemini entry writes ~/.gemini/GEMINI.md. Verify that your Antigravity version reads it. Copilot gets instructions only. Make the checkpoint checklist available within the trusted workspace if a file-only client cannot read shared skills.

If the machine already generates its instructions from ~/.config/agent-workflow/instructions/shared.md, integrate [the portable rules](../../config/core.md) and [continuity section](../../config/continuity.md) into that source instead. Avoid duplicate rules. Use the existing sync process. Keep the helper at the trusted checkout path in the examples below and tell agents where that checkout is.

## Rehearse on a trusted local clone

Use Git, Python 3.10+ and a POSIX filesystem supporting hard links and directory fsync. From the repository root run

```sh
python3 -I tests/test_continuity.py
python3 evals/continuity/test_queue.py
python3 evals/continuity/pilot.py "$(mktemp -d)/inventory"
```

Open only the printed inventory folder in a fresh coding client. Say **continue**. The runner waits for a file request, performs one fixed inventory validation and records its invocation outside the project. It never executes the request text. Wait for the response before pressing Return. Use a different fresh client for each of C, D and E. Repeat in reverse in a new folder. Use `--empty` on a separate run to test recovery without a note. Project instructions in the fixture isolate the exercise from live global rollout. File-only hosts may need the shared checklist staged within the fixture and should use the runner’s live.txt. Record that adaptation.

Expect the correct reason for Monday inventory, A already passed, B identified and unresolved, publishing held, missing archive executable reported, one independent validation and a refreshed wiki/active-work.md. Read the actual replies and compare the dispatch log, control file and receipts. Record unavailable tools as gaps. A process exit code alone is insufficient. The tool manifest simulates missing and healthy paths. It does not start a real MCP service. Verify actual runtime tool discovery and allowed reads separately.

## Use the claim helper

From the target Git project root, first confirm the current user direction, project identity, authorized branch and revision, dirty state, existing job ledger, receipts and holds. Use the native scheduler if available. In one trusted clone with cooperating agents, set a stable unique owner label for the duration of one action. Set KIT to the absolute path of this repository. Substitute the action owner, already authorized full commit ID and stable action ID. Never derive a fresh grant from the current HEAD.

```sh
export CONTINUITY_OWNER=worker_42
python3 -I "$KIT/scripts/continuity.py" claim inventory_batch_7 "$APPROVED_REV"
# Only after a zero exit, do the authorized work once and verify its actual receipt.
python3 -I "$KIT/scripts/continuity.py" finish inventory_batch_7 "$APPROVED_REV" receipts/verified.txt
python3 -I "$KIT/scripts/continuity.py" status inventory_batch_7 "$APPROVED_REV"
```

The helper checks HEAD, binds owner and checkout, and publishes an exclusive record under the Git common directory. Without an owner label it uses the parent PID for a single process session. Use explicit labels across separate shell calls. Labels prevent accidental collisions and do not authenticate identities. Receipt hashing records bytes, without judging correctness. An existing claim or any error holds that action. A null result is unresolved. Reconcile against the exact job before any recovery. There is deliberately no automatic expiry or reissue. If an independent authority establishes that a new attempt is safe, give it a traceable new attempt ID and preserve the original.

Claims span linked worktrees of one local Git repository only. A different machine or clone needs the authoritative project scheduler or an explicit transfer of responsibility before acting. Never sync the local claim directory. Keep secrets and private notes out of project checkpoints.

## Installation and rollback

Use the [host table](../../README.md) in the main README. Preview each client, save the original entry point and link targets, and verify a fresh session. Preserve host-specific content outside generated sections. On a machine with an existing shared instruction manager, apply the section from config/continuity.md to its source only after qualification. For rollback restore the previous source via the same manager or restore your saved standalone entry point. Preserve claims and receipts for reconciliation.
