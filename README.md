# Agent Dashboard

[简体中文](README.zh-CN.md) · [Download v0.1.0](https://github.com/mingmingde5106/agent-dashboard/releases/tag/v0.1.0) · MIT · Local-first

Follow the projects you care about across AI tools. See which conversations need a reply or approval, how often you interacted with a project, and where to resume work.

![English dashboard with four synthetic projects](docs/media/overview-en.png)

## Start on your computer

Download and extract the release ZIP or open a source checkout. macOS users can double-click **Start-Codex.command** to start the board with local Codex discovery. With Python 3.9+:

```sh
python3 dashboard.py serve --codex --open
```

Use `python3 dashboard.py serve --open` for the local board without Codex discovery. Open the board at `http://127.0.0.1:8765`. No API key, package installation or model inference is needed. Stop the server with Ctrl+C.

For an immediate browser-only experience, open **agent-dashboard.html** from the release in a modern browser. Choose **Explore demo** for fictional projects or start with an empty personal board. The offline edition supports manual work. Use the Python launcher for automatic updates. Keep the same browser profile and URL to retain the board.

## What you can do

| Action | Where |
| --- | --- |
| Follow, pin, reorder, archive or restore a project | Overview → New project or Discover → Follow. Open Details for project actions. Pinned projects sort first. |
| Associate conversations from multiple agents | Details → Link session. Choose a discovered session or paste an original conversation URL. |
| Look up recent activity | Switch 7/30 days to see interactions, unique local days and a daily chart. Each project shows its most recent interaction. |
| Find a waiting or failed task | Task monitor → choose one of six states. Open a session link to resume work. |
| Record activity on unsupported platforms | Link the conversation, then select Log interaction or Set status. |
| Keep or move a board | Back up / restore exports project settings and manual activity. Back up SQLite separately. |

## Integration coverage

Codex discovery queries the official local App Server once per minute with `--codex`. The optional trusted hook counts future prompt submissions and observes tool lifecycle events. Historical list updates alone give no prompt counts. Fresh transient states expire after 15 minutes; a terminal result requires explicit evidence. ChatGPT, Work and Dot support user-entered links and status. There is no account-wide cloud synchronization in this release.

[Installation, hooks and upgrades](docs/INSTALL.md) · [Design](docs/DESIGN.md) · [Feasibility](docs/FEASIBILITY.md) · [Adapter guide](docs/ADAPTERS.md) · [Privacy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Development status](docs/PROGRESS.md)
