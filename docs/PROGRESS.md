# Development log

| Stage | Status | Evidence / completion condition |
| --- | --- | --- |
| 1 · Feasibility | Verified, with scope limits | Isolated App Server handshake/list. Official hook and directory docs reviewed in FEASIBILITY.md. |
| 2 · Product and architecture | Designed | DESIGN.md specifies discovery, association, counting, reliability and persistence. |
| 3 · MVP | Implemented | Offline board, loopback read-only feed, SQLite, snapshot adapter and local hook package. |
| 4 · Regression loop | Local checks passed | Python and Node suites; Chromium UI journeys on the offline build. Bounded opt-in Codex repair/retest driver. |
| 5 · Distribution | Prepared locally | English/Chinese docs, three rendered PNGs, synthetic data, CI, release tooling. Remote publication tracked below. |

## Verification notes

- Local macOS CLI accepted the marketplace definition but initially rejected the portable manifest alone. Added its compatible .codex-plugin/plugin.json and verified plugin installation in a fresh temporary profile. Production user settings were untouched.
- Exercised the actual collector against the isolated live App Server. An empty profile returned zero events. A local protocol fixture verified pagination with populated responses and privacy projection.
- Chromium UI checks covered create, follow, pin, association, source navigation URL, status, filters, archive/restore, persistence, 7/30-day switch, locale, theme, mobile width and demo isolation. An early offscreen capture was blank. Switched to Chromium page painting, added a nonblank-image assertion and inspected the final synthetic renders.
- Host sandbox disallows binding a TCP port. Verified HTTP route handling and host validation in-process; the listening-socket test runs in CI and the publishing script. The full local HTTP smoke and hosted CI are pending outside this sandbox.
- No real-account conversations, prompts or enterprise samples were used for tests or screenshots. Local plugin installation was verified; end-user hook trust and live desktop event delivery were not enabled/tested.
- Account-wide ChatGPT, Work and Dot state discovery remains unverified. Directory review requires a verified identity and supported capabilities. See COMMUNITY.md.

## Release status

The local GitHub CLI is unavailable, shell DNS cannot reach GitHub, and the connected GitHub integration lacks repository-create and release-create operations. The intended repository name was unavailable to a read check (404). No remote release is claimed here. Run scripts/publish.sh from the clean tagged checkout with the intended GitHub CLI account to create the public repository, push without force and upload the audited release assets.
