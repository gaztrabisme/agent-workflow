# agent-workflow

One set of working instructions, six skills and a small memory for coding agents, the same on every machine.

For the optional eleven-service installer, see [MCP setup and verification](MCP.md). It supports Claude Code, Codex, Antigravity and Copilot CLI. Private tools require local sources or existing launchers.

## Set it up

You need Git, Bash and Python 3.9 or later. Look first, then install:

    git clone https://github.com/gaztrabisme/agent-workflow.git ~/agent-workflow
    cd ~/agent-workflow
    ./install.sh --host=claude --hooks --dry-run
    ./install.sh --host=claude --hooks

Then write what is true only for this machine in `~/.claude/machine.md` and start a new session. That file never leaves the machine.

| Agent | Command | Instructions go to |
|---|---|---|
| Claude Code | `./install.sh --host=claude --hooks` | `~/.claude/CLAUDE.md` |
| Codex | `./install.sh --host=codex` | `~/.codex/AGENTS.md` |
| Gemini CLI | `./install.sh --host=gemini` | `~/.gemini/GEMINI.md` |
| GitHub Copilot CLI | `./install.sh --host=copilot` | `~/.copilot/copilot-instructions.md` (instructions only) |
| Any other | `./install.sh --host=generic` | `~/.agent-workflow.md`, for you to hand to the agent |

Your own instructions stay: the shared part is put between two markers and only that part is replaced. A skill of yours with the same name is kept.
Settings are copied before the hooks are added. Skills are links, so keep the folder where it is; on Windows use WSL.

## Automatic instruction sync

Edit [the common policy](config/core.md) and [handoff rules](config/continuity.md) once. After installing all four clients, run the watcher from the trusted checkout.

```bash
./install.sh --sync=watch --host=claude --host=codex --host=gemini --host=copilot
```

Omit clients you do not use. The watcher updates managed text every 30 seconds. Host-specific text stays outside the markers. [Enable automatic startup on macOS or Linux, check drift and stop sync](SYNC.md). Sync is optional and local to this checkout. It does not fetch updates or configure accounts, plugins or MCP servers.

## Updates and removal

**If migrating from a legacy symlink installation:** save a copy of `~/.claude/machine.md` first, because it may be a link into the old folder. Then remove
the links into the old folder (`~/.claude/CLAUDE.md`, `~/.claude/machine.md`, `~/.agent-workflow` and those in `~/.claude/skills`) and its hooks in
`~/.claude/settings.json`. Clone into a new folder, install, and put your copy of `machine.md` back as a normal file.

**Update:** Stop the watcher, review changes before pulling, then repeat the scoped install and restart the watcher. If a lesson you approved clashes with the update, Git stops and you choose.

**Take it out:** stop and disable sync first. Remove the part between the markers, the two hooks in `~/.claude/settings.json`, the links in the skills folder and
the link `~/.agent-workflow`. `~/.claude/machine.md` and `~/.claude/learning` are yours to keep or delete.

## Continue in another agent

Record the goal, last verified result, holds, pending job IDs and next safe action in the project's `wiki/active-work.md`. Open the same project in a fresh client and ask it to continue. The [shared rule](config/continuity.md) tells the receiving agent to check the live records first. A saved note cannot authorize work.

The [handoff exercise](evals/continuity/README.md) includes a local claim helper for cooperating agents using one Git clone. Different clones or machines need a shared scheduler or a confirmed transfer of responsibility. If a shared instruction manager already owns the host files, add the rule to its source instead of installing over it.

## What is in it

- `config/core.md`: the instructions. They size a task first, look things up in a book library when one is connected (an MCP server called
  `knowledge-base`, not included), and hold a workflow for building a product from a request. The policy covers whole-library search, a second search when evidence is weak, returning-owner decision briefs, failure analysis, provider readiness and quota checks. Optional services and the root-cause-analysis skill are not bundled.
- `config/hooks/corrections.py`: when you correct Claude Code, it saves the correction at once, for the project or for every project.
- `config/hooks/learn.py`: reminds a long session to save, and brings up a lesson that keeps coming back. It changes nothing without your yes. A change you
  approve is committed in this folder only. Without sync, run the install command again to use it.
- `config/bin/goose-local`: Goose with a local model served by oMLX, on a Mac. It starts with your corrections, cannot reach the internet, and
  does not start when memory is short. Run it as `~/.agent-workflow/config/bin/goose-local` in a project folder. Set `GOOSE_LOCAL_MODEL` and `GOOSE_LOCAL_MODEL_GB` to your model's name and size.
- `skills/`: ai-product-discovery, checkpoint, design-thinking, end-state-design, one-picture, testable-intent. The page and label tools of
  `one-picture` need Google Chrome on a Mac.
- `tools/wiki`: keeps a project's log and checks its links. Install it with `uv tool install ./tools/wiki` (needs uv and the internet).

Corrections, lessons and machine facts are kept in your home folder and your projects, never here.
