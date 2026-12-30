# Keep global instructions in sync

Install each client once using the [setup table](README.md#set-it-up). Run the commands below in Bash from the trusted checkout. Select only clients you installed. Use one checkout and one watcher per profile.

```bash
hosts=(--host=claude --host=codex --host=gemini --host=copilot)
./install.sh --sync=check "${hosts[@]}"
./install.sh --sync=once "${hosts[@]}"
./install.sh --sync=watch "${hosts[@]}"
```

The first command reports drift without writing. The second repairs it once. The last runs immediately, checks every 30 seconds and stops on Ctrl-C. Set a different period with `--interval=10`. For automatic startup choose one service below instead of leaving the foreground watcher running.

Edit [core.md](config/core.md) for shared policy and [continuity.md](config/continuity.md) for handoffs. Use your editor’s atomic save. Local edits apply even before a commit. Keep client-only instructions above or below the managed markers. Claude keeps its machine import. Start a fresh conversation to pick up changes in clients that cache instructions.

The watcher reads local Markdown. It never fetches Git updates, logs in, dispatches work or updates hooks, skills, secrets or MCP settings. Review upstream changes before bringing them into this checkout. The service runs the checkout’s Python script with your user privileges. Keep the checkout and interpreter under trusted control. Stop the service before switching branches or moving the checkout. After a reviewed update, reinstall changed skills or hooks and restart the service to pick up code changes.

## macOS

Use a stable Python installation and a checkout accessible to background jobs. This creates a per-user LaunchAgent. Stop on any error. Review the generated paths before the last command. If the file exists, stop the existing service and check ownership before replacing it.

```bash
job="$HOME/Library/LaunchAgents/org.agent-workflow.public-instructions.plist"
mkdir -p "$HOME/Library/LaunchAgents"
definition=$(./install.sh --sync=service "${hosts[@]}") &&
  ( set -C; printf '%s\n' "$definition" > "$job" )
plutil -p "$job"
launchctl bootstrap "gui/$(id -u)" "$job"
```

Check the service with `launchctl print "gui/$(id -u)/org.agent-workflow.public-instructions"`. To stop it and prevent startup at next login, run the following for the file you created.

```bash
launchctl bootout "gui/$(id -u)" "$job"
mv "$job" "$job.disabled"
```

## Linux with a systemd user session

Use the same Bash array above. Stop on any error and inspect the unit before enabling it. The service uses the home directory of the logged-in user.

```bash
unit="$HOME/.config/systemd/user/agent-workflow-instructions.service"
mkdir -p "$HOME/.config/systemd/user"
definition=$(./install.sh --sync=service "${hosts[@]}") &&
  ( set -C; printf '%s\n' "$definition" > "$unit" )
cat "$unit"
systemctl --user daemon-reload
systemctl --user enable --now agent-workflow-instructions.service
```

Check with `systemctl --user status agent-workflow-instructions.service`. Stop automatic startup with `systemctl --user disable --now agent-workflow-instructions.service`. On systems without a user service manager, run the foreground watcher.

## Verify and recover

Add a harmless temporary line to the shared policy. After one interval, run `./install.sh --sync=check "${hosts[@]}"` and check a fresh session. Remove the line and verify again. Check returns zero for agreement and a nonzero status for drift or errors. File agreement cannot establish client behavior.

Every selected target must already have exactly one installed block. A missing file, ambiguous marker, symlink, hard link, foreign owner, group or world write access, empty source or merge conflict can hold the batch. Files must be UTF-8 and at most 1 MiB. Check the reported path and fix the problem at its source. Never replace a foreign link just to silence a check. A watcher retries on the next interval. Each replacement is atomic per file. Checks before and after replacement can detect conflicting edits but cannot lock out another editor. Pause sync before editing a generated host file. An interruption can leave some clients behind until the next successful pass. A separate manager at `~/.config/agent-workflow/instructions/shared.md` takes precedence. Use that manager instead of running both.
