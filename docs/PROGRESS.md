# Development log

| Stage | Status | Evidence / completion condition |
| --- | --- | --- |
| 1 · Feasibility | Verified, with scope limits | Isolated App Server handshake/list. Official hook and directory docs reviewed in FEASIBILITY.md. |
| 2 · Product and architecture | Designed | DESIGN.md specifies discovery, association, counting, reliability and persistence. |
| 3 · MVP | Implemented | Offline board, loopback read-only feed, SQLite, snapshot adapter and local hook package. |
| 4 · Regression loop | Local checks passed | Python and Node suites; Chromium UI journeys on the offline build. Bounded opt-in Codex repair/retest driver. |
| 5 · Distribution | v0.1.0 released | Public source, tagged version and four downloadable assets verified. |

## Verification notes

- Local macOS CLI accepted the marketplace definition but initially rejected the portable manifest alone. Added its compatible .codex-plugin/plugin.json and verified plugin installation in a fresh temporary profile. Production user settings were untouched.
- Exercised the actual collector against the isolated live App Server. An empty profile returned zero events. A local protocol fixture verified pagination with populated responses and privacy projection.
- Chromium UI checks covered create, follow, pin, association, source navigation URL, status, filters, archive/restore, persistence, 7/30-day switch, locale, theme, mobile width and demo isolation. An early offscreen capture was blank. Switched to Chromium page painting, added a nonblank-image assertion and inspected the final synthetic renders.
- Host sandbox disallows binding a TCP port. Verified HTTP route handling and host validation in-process; the listening-socket test runs in CI and the publishing script. The hosted macOS and Linux jobs passed the live HTTP smoke test; the hosted Chromium UI job also passed.
- No real-account conversations, prompts or enterprise samples were used for tests or screenshots. Local plugin installation was verified; end-user hook trust and live desktop event delivery were not enabled/tested.
- Account-wide ChatGPT, Work and Dot state discovery remains unverified. Directory review requires a verified identity and supported capabilities. See COMMUNITY.md.

## Release status

The [public repository](https://github.com/mingmingde5106/agent-dashboard) is online. All 49 initial file paths, blob contents and executable bits matched the locally audited source tree. The [first hosted run](https://github.com/mingmingde5106/agent-dashboard/actions/runs/46034161353) passed all three jobs. Source-control integration used the GitHub repository API because shell DNS was unavailable.

Publishing v0.1.0 through GitHub Releases starts the package workflow on its tag. It runs regression tests, starts the local HTTP service for a smoke test, audits tracked files, builds the two ZIPs and the offline HTML, verifies SHA-256, and uploads all four assets to that release. The community kit and local hook plugin are included; official directory listing remains pending.

The [published v0.1.0 release](https://github.com/mingmingde5106/agent-dashboard/releases/tag/v0.1.0) points at commit `bf0e1f0`. The [release-commit checks](https://github.com/mingmingde5106/agent-dashboard/actions/runs/46036700299) and [package job](https://github.com/mingmingde5106/agent-dashboard/actions/runs/46036986330) succeeded. GitHub reports the full bundle, standalone HTML, hook ZIP and SHA256SUMS as uploaded.
