#!/bin/sh
# Publish the audited local tag using the authenticated GitHub CLI.
set -eu
cd "$(dirname "$0")/.."
command -v gh >/dev/null || { echo "Install and sign in to the GitHub CLI first." >&2; exit 1; }
account=$(gh api user --jq .login)
repo="$account/agent-dashboard"
tag=v0.1.0
test "$(git rev-parse HEAD)" = "$(git rev-list -n 1 "$tag")"
test -z "$(git status --porcelain)"
./scripts/check.sh
python3 tests/http_smoke.py
python3 scripts/package.py
if ! git remote get-url origin >/dev/null 2>&1; then
    # Creating a new repository fails safely if that name is already taken.
    gh repo create "$repo" --public --source=. --remote=origin --description "A local-first workspace for AI agent projects and tasks"
fi
case "$(git remote get-url origin)" in
    "https://github.com/$repo"|"https://github.com/$repo.git"|"git@github.com:$repo.git") ;;
    *) echo "Origin does not match the current GitHub account." >&2; exit 1;;
esac
git push origin HEAD:refs/heads/main "refs/tags/$tag"
gh release create "$tag" dist/agent-dashboard-v0.1.0.zip dist/agent-dashboard.html dist/dashboard-hooks-v0.1.0.zip dist/SHA256SUMS --verify-tag --repo "$repo" --title "Agent Dashboard v0.1.0" --notes-file docs/RELEASE-v0.1.0.md
