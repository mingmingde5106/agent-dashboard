"""Create a self-contained, offline-capable board page from the shipped UI."""

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(destination):
    web = ROOT / "web"
    html = (web / "index.html").read_text(encoding="utf-8")
    html = html.replace(
        '<link rel="stylesheet" href="style.css">',
        "<style>" + (web / "style.css").read_text(encoding="utf-8") + "</style>",
    )
    for name in ["model.js", "demo.js", "ui.js"]:
        html = html.replace(
            '<script src="' + name + '"></script>',
            "<script>" + (web / name).read_text(encoding="utf-8") + "</script>",
        )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "destination", type=Path, nargs="?", default=ROOT / "dist/agent-dashboard.html"
    )
    build(parser.parse_args().destination)
