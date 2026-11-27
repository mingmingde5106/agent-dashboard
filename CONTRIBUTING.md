# Contributing

Use Python 3.9+ and Node.js 20+ for development. The board itself needs no npm packages.

1. Create a focused branch and describe the affected user journey.
2. Run `./scripts/check.sh`. Reproduce failures using synthetic input, fix the cause, add a regression if current coverage misses it, and rerun the same command.
3. Run `python3 tests/http_smoke.py` where loopback is allowed. For UI changes install the optional test dependency `PySide6==6.9.2` and run `python3 tests/browser_smoke.py`. Linux CI uses Xvfb.
4. Run `git add` for the intended files, then `python3 scripts/audit.py`. Read the staged diff. Use a synthetic demo for screenshots. Avoid copying actual App Server or hook payloads into issues.
5. Open a pull request describing evidence, permissions and backwards compatibility. CI reruns on each pushed fix. Maintainers keep docs/PROGRESS.md current when integration evidence or release status changes.

A regression loop is successful when the reproducer, core suite and affected UI flow pass on the fixed revision. CI reports failures and requires a new patch to retry. It has read-only repository permissions.

For an opt-in automatic test → local Codex patch → retest cycle, run `python3 scripts/repair_loop.py --max-repairs 2` in a development checkout. The loop stops on green tests, a failed repair or the repair budget. It passes the last 12,000 characters of test output to the configured Codex CLI. Use synthetic tests only. Agent access and usage follow your own CLI configuration. Set `--max-repairs 0` for checks only. The loop never invokes a Git publish command. Review the resulting diff before committing.
