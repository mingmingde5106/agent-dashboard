"""Exercise the shipped UI in Qt WebEngine (Chromium) and optionally capture demo PNGs."""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QEventLoop, QTimer, QUrl, QSizeF, QMarginsF
from PySide6.QtGui import QPageLayout, QPageSize
from PySide6.QtPdf import QPdfDocument
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.build import build

parser = argparse.ArgumentParser()
parser.add_argument("--screenshots", type=Path)
args = parser.parse_args()
temp = tempfile.TemporaryDirectory()
os.environ["XDG_DATA_HOME"] = temp.name
app = QApplication([])
window = QWebEngineView()
window.resize(1360, 940)
window.show()


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def js(expression):
    loop = QEventLoop()
    results = []

    def done(value):
        results.append(value)
        loop.quit()

    window.page().runJavaScript("JSON.stringify(" + expression + ")", 0, done)
    QTimer.singleShot(5000, loop.quit)
    loop.exec()
    if not results:
        raise RuntimeError("UI script timed out")
    return json.loads(results[0]) if results[0] else None


def click(action, value=None):
    selector = '[data-act="' + action + '"]'
    if value is not None:
        selector += '[data-id="' + value + '"]'
    assert js("Boolean(document.querySelector(" + json.dumps(selector) + "))"), action
    js("document.querySelector(" + json.dumps(selector) + ").click()")


def submit(values):
    for key, value in values.items():
        js("document.querySelector('[name=" + key + "]').value=" + json.dumps(value))
    js("document.getElementById('form').requestSubmit()")
    wait(50)
    assert not js("document.getElementById('dialog').open"), js(
        "document.getElementById('form-error').textContent"
    )


def snap(name):
    if args.screenshots:
        args.screenshots.mkdir(exist_ok=True, parents=True)
        wait(150)
        # Rasterize the actual Chromium page paint, including offscreen CI runs.
        js("document.body.style.webkitPrintColorAdjust='exact'")
        layout = QPageLayout(
            QPageSize(
                QSizeF(window.width() * 0.75, window.height() * 0.75), QPageSize.Point
            ),
            QPageLayout.Portrait,
            QMarginsF(0, 0, 0, 0),
            QPageLayout.Point,
        )
        pdf = Path(temp.name) / (name + ".pdf")
        loop = QEventLoop()
        window.page().pdfPrintingFinished.connect(loop.quit)
        window.page().printToPdf(str(pdf), layout)
        QTimer.singleShot(8000, loop.quit)
        loop.exec()
        window.page().pdfPrintingFinished.disconnect(loop.quit)
        doc = QPdfDocument()
        assert doc.load(str(pdf)) == QPdfDocument.Error.None_
        rendered = doc.render(0, window.size())
        assert rendered.save(str(args.screenshots / name))
        colors = {
            rendered.pixelColor(x, y).rgb()
            for x in range(0, window.width(), 10)
            for y in range(0, window.height(), 10)
        }
        assert len(colors) > 15, "Blank capture"


def open_page(url):
    loop = QEventLoop()
    window.loadFinished.connect(loop.quit)
    window.load(url)
    QTimer.singleShot(15000, loop.quit)
    loop.exec()
    window.loadFinished.disconnect(loop.quit)
    assert js("typeof Board === 'object'")


page = Path(temp.name) / "agent-dashboard.html"
build(page)
url = QUrl.fromLocalFile(str(page))
open_page(url)
js("localStorage.setItem('ad.lang','en')")
js("localStorage.setItem('ad.theme','light')")
open_page(url)
assert js("document.querySelectorAll('.card').length") == 0
click("demo")
assert js("document.querySelectorAll('.card').length") == 4
snap("overview-en.png")
click("lang")
click("theme")
assert js("document.documentElement.lang") == "zh"
snap("overview-zh-dark.png")
click("range", "30")
assert js("document.querySelectorAll('.bars i').length") == 30
click("page", "discover")
click("follow")
assert js("document.querySelectorAll('[data-act=follow]').length") == 1
click("page", "home")
assert js("document.querySelectorAll('.card').length") == 5
click("demo")
assert js("document.querySelectorAll('.card').length") == 0
click("create")
submit({"name": "Synthetic project"})
pid = js("JSON.parse(localStorage.getItem('ad.v1.board')).projects[0].id")
click("create")
submit({"name": "Second synthetic project"})
second = js("JSON.parse(localStorage.getItem('ad.v1.board')).projects[1].id")
click("up", second)
assert js("JSON.parse(localStorage.getItem('ad.v1.board')).projects[0].id") == second
click("down", second)
click("expand", pid)
click("link", pid)
submit({"agent": "Work", "name": "Test task", "url": "https://example.org/task"})
assert (
    js("document.querySelector('.session a').getAttribute('href')")
    == "https://example.org/task"
)
click("link", pid)
submit(
    {
        "agent": "ChatGPT",
        "name": "Synthetic review",
        "url": "https://example.org/review",
    }
)
assert js("document.querySelectorAll('.session').length") == 2
click("assign")
submit({"project": second})
assert js("document.querySelectorAll('.session').length") == 1
click("status")
submit({"status": "reply"})
click("log")
click("status")
submit({"status": "completed"})
click("page", "tasks")
click("filter", "completed")
assert js("document.querySelectorAll('.session').length") == 1
click("page", "home")
click("expand", pid)
click("pin", pid)
click("archive", pid)
click("page", "archive")
click("expand", pid)
click("archive", pid)
open_page(url)
assert js("document.querySelectorAll('.card').length") == 2
assert js("JSON.parse(localStorage.getItem('ad.v1.board')).projects[0].pinned")
click("demo")
window.resize(390, 844)
wait(200)
assert js("document.documentElement.scrollWidth<=innerWidth")
snap("mobile.png")
print(
    "UI journeys passed: create, pin, follow, manual link, status, interaction, filter, archive, restore, persistence, locale, theme, mobile, demo isolation."
)
window.close()
