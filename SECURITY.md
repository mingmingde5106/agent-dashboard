# Privacy and security

| Location | Contents |
| --- | --- |
| User profile, ~/.agent-dashboard/feed.sqlite3 | Normalized metadata: source and opaque IDs, workspace label, event type, timestamp and status. Set AGENT_DASHBOARD_HOME to change the directory. |
| Browser localStorage | Project names, pins, associations, order, manually entered links and events, preferences. Demo data uses a separate board key. |
| Optional board backup | Plain JSON with project metadata and manual URLs/status. Keep private. |
| Public repository and screenshots | Synthetic fixtures, source, documents and demo renders. |

The dashboard serves an allowlist of routes on 127.0.0.1, verifies the Host header and does not grant cross-origin access. Its HTTP API is read-only. It has no analytics, external fonts, remote scripts or model invocation. Other processes on the same computer can reach the loopback feed. Local storage is unencrypted; use a trusted device and profile. Do not expose this service through a proxy or LAN listener.

The official App Server can include previews in its list replies. The collector discards text, paths, repository metadata and model details before writing records. A hook may receive prompt text, tool input and transcript paths on stdin. It never reads the referenced transcript or serializes raw hook input. Explicitly opening a link sends you to its destination. Codex itself has its own permissions and network configuration.

For removal, stop the board, uninstall the trusted hook, clear the board's browser site data and remove the dashboard data directory and any backups you created. Git and release archives exclude those locations. For a suspected vulnerability use the maintainer's private reporting channel if one is enabled. For a public issue share only a synthetic reproducer without credentials or actual conversations.
