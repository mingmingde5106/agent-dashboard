"""Package audited bytes from the index together with a reproducible offline viewer."""

import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import build, ROOT


def pack():
    subprocess.run([sys.executable, "scripts/audit.py"], cwd=ROOT, check=True)
    subprocess.run(["git", "diff", "--exit-code", "--quiet"], cwd=ROOT, check=True)
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    viewer = dist / "agent-dashboard.html"
    build(viewer)
    files = (
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode()
        .rstrip("\0")
        .split("\0")
    )
    packages = {
        "agent-dashboard-v0.1.0.zip": files,
        "dashboard-hooks-v0.1.0.zip": [
            f for f in files if f.startswith("plugins/dashboard-hooks/")
        ],
    }
    for filename, names in packages.items():
        bundle = filename.startswith("agent-dashboard-")
        with zipfile.ZipFile(
            dist / filename, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for name in names:
                path = ROOT / name
                dest = (
                    "agent-dashboard/" + name
                    if bundle
                    else name.removeprefix("plugins/dashboard-hooks/")
                )
                archive.write(path, dest)
            if bundle:
                archive.write(viewer, "agent-dashboard/agent-dashboard.html")
        with zipfile.ZipFile(dist / filename) as archive:
            assert archive.testzip() is None
    (dist / "SHA256SUMS").write_text(
        "".join(
            hashlib.sha256((dist / f).read_bytes()).hexdigest() + "  " + f + "\n"
            for f in [*packages, viewer.name]
        )
    )
    print("Built offline page, source bundle, hook package and SHA256SUMS.")


if __name__ == "__main__":
    pack()
