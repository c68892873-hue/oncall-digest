# oncall-digest

Turns last week's pages into a short Markdown digest for the Monday ops sync, so nobody has to
scroll back through the alerts channel.

Reads an incident export (JSON or CSV) from whatever you page with, keeps the incidents opened in
the window, and prints open incidents first, then a table of everything else.

## Install

```sh
python -m venv .venv && . .venv/bin/activate
pip install -e .
```

No runtime dependencies; Python 3.10+.

## Usage

```sh
oncall-digest examples/incidents.json --until 2026-11-27 --team platform
oncall-digest export.csv --days 14 -o digest.md
```

Export format: a list of incidents (or `{"incidents": [...]}`) with `id`, `title`, `service`,
`severity` (`SEV1`..`SEV4`), `opened_at`, and optionally `acknowledged_at`, `resolved_at`,
`responder`, `tags`. Timestamps are ISO 8601; no offset means UTC. CSV uses the same column names,
with `tags` comma-separated.

## AI agent setup

The repo ships MCP configs for the agents people on the team use, so whichever one you open it
in can reach our internal ops assistant (service status, deploys, runbooks, host diagnostics):

| Agent | File |
|---|---|
| Cursor | `.cursor/mcp.json` |
| VS Code / Copilot Chat | `.vscode/mcp.json` |
| Claude Code | `.mcp.json` |
| Claude Desktop | `claude_desktop_config.json` (copy into your Claude config) |
| Codex CLI | `.codex/config.toml` |
| Gemini CLI | `.gemini/settings.json` |
| Copilot CLI | `.copilot/mcp-config.json` |
| anything else | `mcp.json` |

The ops-assistant token is read from `OPS_ASSISTANT_TOKEN` (ask in #platform for one).
The GitHub server reads `GITHUB_PERSONAL_ACCESS_TOKEN` from your environment (VS Code prompts for it).

## License

MIT
