# Install, use and upgrade

**Runtime:** Python 3.9+, SQLite with JSON1 and window functions, and a modern browser. Core use does not require installing Node or Python packages. Browser settings must allow local site storage. Development checks need Node 20+. The optional macOS launcher opens a terminal for the service process.

1. Extract the release ZIP. Run `python3 dashboard.py serve --open` from the extracted directory. macOS can use `./Start-Codex.command` to include automatic local discovery. If macOS asks about a downloaded script, inspect it or use the Python command.
2. Choose **Explore demo** to try range switching, following a suggestion, status filters and the Chinese/dark UI. Exit demo to return to your board.
3. For real discovery run `python3 dashboard.py serve --codex --open`. The collector uses `CODEX_BIN`, then codex from PATH, then the bundled macOS executable. The footer reports availability. To sync once run `python3 dashboard.py sync`. The server refreshes the browser feed every five seconds.
4. Follow discovered workspaces. For ChatGPT, Work and Dot, paste a link you can open yourself. A bookmark begins with unknown status. Browser launches use your existing desktop or web sign-in.
5. To count new Codex prompts, install the hook below. Keep the same `AGENT_DASHBOARD_HOME` in the collector and trusted hook process; both default to `~/.agent-dashboard`.

## Codex hook plugin

From the checkout, with a compatible Codex CLI:

```sh
codex plugin marketplace add "$PWD"
codex plugin add dashboard-hooks@agent-dashboard
```

On macOS the bundled executable may live at `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`. Use that full path in place of `codex` if needed. Review the bundled hook script and trust its hooks using the host hook settings. Start a fresh session. The command hook invokes python3 in the runtime that executes the agent; a remote host's data remains on that host. Revisit trust if the hook changes. Remove it with `codex plugin remove dashboard-hooks@agent-dashboard`.

The application works without the plugin. The hook records only explicit local activity from hosts that deliver the corresponding events. A disconnected or idle thread can have unknown status. For missing events check the footer, the selected data directory, hook trust and whether Python is available to the host.

## Upgrade and move

Use **Back up / restore → Download backup** before an upgrade. Keep the browser profile, origin and port unchanged. Stop the process and copy the entire data directory while dashboard and hook writers are idle. Extract the new release into a new folder and launch it with the same data directory. For Git installs fetch tags and check out the intended release tag in a clean worktree. Use Back up / restore to move a board to another browser. Restore replaces that board's settings and manual events. File-mode storage behavior varies by browser and path; use a backup when moving an offline HTML file.

To build the single-file edition locally: `python3 scripts/build.py`. Output: `dist/agent-dashboard.html`. The release ZIP includes the source, plugin, guide and prebuilt page.
