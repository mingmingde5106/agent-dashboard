"""Scan the actual Git index before packaging. Report filenames, never matching values."""

import re
import subprocess
import sys
from pathlib import PurePosixPath

files = (
    subprocess.check_output(["git", "ls-files", "-z"]).decode().strip("\0").split("\0")
)
patterns = [
    rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
    rb"gh[pousr]_[a-zA-Z0-9]{30,}",
    rb"github_pat_[a-zA-Z0-9_]{35,}",
    rb"sk-[a-zA-Z0-9_-]{32,}",
    rb"AKIA[A-Z0-9]{16}",
    rb"/Users/[^ /\n]+/(?:Documents|Library|\.codex)/",
]
issues = []
for name in filter(None, files):
    p = PurePosixPath(name)
    if (
        any(x in {"node_modules", "sessions", ".git", "__pycache__"} for x in p.parts)
        or p.name.startswith(".env")
        or p.suffix in {".sqlite", ".sqlite3", ".db", ".log", ".pem", ".key"}
    ):
        issues.append(name)
        continue
    blob = subprocess.check_output(["git", "show", ":" + name])
    if p.suffix == ".png":
        if not name.startswith("docs/media/") or not blob.startswith(b"\x89PNG\r\n"):
            issues.append(name)
        continue
    if b"\0" in blob or any(re.search(pattern, blob) for pattern in patterns):
        issues.append(name)
if issues:
    sys.exit("Review staged files: " + ", ".join(issues))
print("Public-file scan passed:", len(list(filter(None, files))), "indexed paths")
