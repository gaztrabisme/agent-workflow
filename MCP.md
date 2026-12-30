# Portable MCP setup

Use Python 3.11 or later on macOS or Linux. Run commands from a trusted checkout as the account that runs your clients. Close the clients before writing their configuration. Keep the repository and installed dependencies in place.

The [registry](config/mcp.json) defines eleven stdio services. The installer handles Claude Code, Codex, Gemini via Antigravity and GitHub Copilot CLI. This setup is separate from instruction sync. Updating a service definition requires another install.

## Already have the services?

Run `python3 scripts/mcp.py list`. The registry looks up executable names on PATH and stores absolute paths. If your commands differ, create a private JSON file outside the checkout at `~/.config/agent-workflow/mcp-local.json`. A partial map replaces only the entries it names. This example uses a launcher you provide.

```json
{
  "mcpServers": {
    "books": {"command": "/opt/tools/books-mcp", "args": []}
  }
}
```

Use `--local /absolute/path/to/file.json` instead to select a different file for a command. Only use trusted commands. Do not put tokens, session cookies or passwords in arguments. These arguments are copied into client settings. Nonempty environment maps are rejected. Keep login state in the service's supported local credential store. A launcher may set up its own environment. Do not copy someone else's client profiles.

## Build from trusted sources

The public repository contains the installer and Wiki source. The other services use packages, native programs and private sources. A clone alone cannot supply accounts, a private book library, hardware or provider access.

Install Git, uv, Python 3.11, Node 22 or later and npm. Put OpenBoard's `openboard` helper on PATH and open the app once to initialize its store. Install the private knowledge base in its own directory, including its virtual environment and database, and verify the database is running. Use a trusted local directory with the layout below. Do not put this directory in Git.

| Service | What prepare uses |
| --- | --- |
| subagent | `subagent/` Python project with the subagent-mcp entry point |
| subagent-v1 | `subagent-v1/` Python project in its own environment with independent configuration and state |
| autoresearch | `autoresearch/` Python project installed with the kit's subagent dependency |
| books | `books/books_mcp/server.py` and its package. Keep this folder writable for local state |
| tyto-camera | `tyto-camera/` Python project providing tyto.control.camera_mcp with camera dependencies |
| knowledge-base | Separate installed checkout passed to `--kb` |
| openboard | Installed OpenBoard CLI and its local store |
| github-docs | Fixed Git revision built locally with the repository's npm lock |
| chrome-devtools | Version 1.17.0. A separately enabled, trusted loopback browser on port 9222 is needed for browser actions |
| markitdown | markitdown-mcp 0.0.1a9 |
| wiki | This checkout's tools/wiki project |

Supply the main worker's provider configuration at `~/.config/subagent/config.toml` and the second worker's at `~/.config/subagent-next/config.toml`. They use distinct state directories. Review worker access before dispatch. For a discovery-only setup, use the provider example that matches your existing client and leave the second worker's file empty. The installer does not enable providers, change sandbox permissions, sign in, open a browser port, operate a camera or acquire books.

```sh
python3 scripts/mcp.py prepare --kit "$HOME/private-kit" --kb "$HOME/kb-v18" --dry-run
python3 scripts/mcp.py prepare --kit "$HOME/private-kit" --kb "$HOME/kb-v18"
```

Prepare installs packages over the network, including build dependencies. Only use reviewed source and a trusted PATH. Builds run with your account's privileges. It creates isolated environments in `~/.config/agent-workflow/services-*` and writes the local bindings file. It refuses to replace that file. To rebuild, preserve the old bindings and environments until the new installation has passed its checks. If you rely on a promoted worker with a pinned launcher or a provider guard, use the existing launcher in your local bindings instead of changing the deployment.

## Install and verify

```sh
python3 scripts/mcp.py install --dry-run
python3 scripts/mcp.py install
python3 scripts/mcp.py check
python3 scripts/mcp.py probe
```

Omit the host flag to select all four clients. To limit changes, repeat `--host claude`, `--host codex`, `--host gemini` or `--host copilot` on install and each check.

| Client | User configuration |
| --- | --- |
| Claude Code | `~/.claude.json` |
| Codex | `~/.codex/config.toml` |
| Antigravity | `~/.gemini/config/mcp_config.json` |
| Copilot CLI | `~/.copilot/mcp-config.json` |

Install plans all selected edits before writing. It preserves unrelated settings and keeps a hash-only ownership record at `~/.config/agent-workflow/mcp-managed.json`. Existing equivalent entries stay user-owned. If a name conflicts, inspect your existing command and approvals. Keep one manager per entry. Back up your files before migrating from a different manager. Symlinks, malformed settings and ambiguous changes stop the install. Copilot exposes the full tool list for new services except camera controls, which are limited to status, snapshot, adjust, zoom and nod. Normal client permission checks still apply.

Check verifies the projected commands and executable paths without starting servers. Probe starts those commands as your account and requests initialization and the first tool list. No business tools are called. A successful probe establishes discovery only. Restart each client and check its MCP menu. Verify service-specific permissions, data access and hardware separately before relying on operations.
