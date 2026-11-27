import json
import os
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import dashboard as app
from adapters.codex import project_thread
from feed import append, checked, connect, recent
from observe import normalize
from scripts.build import build

NOW = 1700000000


def hook(name="UserPromptSubmit"):
    return {
        "cwd": "/fixture/atlas",
        "session_id": "synthetic",
        "turn_id": "turn-1",
        "hook_event_name": name,
        "prompt": "SYNTHETIC_PRIVATE_TEXT",
        "tool_input": {"test": "SYNTHETIC_PRIVATE_TEXT"},
        "transcript_path": "/not-public/transcript",
        "last_assistant_message": "SYNTHETIC_PRIVATE_TEXT",
    }


class Backend(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = patch.dict(os.environ, {"AGENT_DASHBOARD_HOME": self.tmp.name})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_hook_projection_drops_content_and_full_path(self):
        event = normalize(hook(), NOW)
        self.assertEqual(checked(event)["label"], "atlas")
        self.assertEqual(event["kind"], "interaction")
        self.assertNotIn("SYNTHETIC_PRIVATE", json.dumps(event))
        self.assertNotIn("/fixture", json.dumps(event))
        self.assertNotIn("transcript", json.dumps(event))

    def test_unknown_stop_and_permission(self):
        self.assertEqual(normalize(hook("Stop"), NOW)["state"], "unknown")
        self.assertEqual(normalize(hook("PermissionRequest"), NOW)["state"], "approval")
        self.assertIsNone(normalize(hook("SessionStart"), NOW))
        raw = hook()
        del raw["turn_id"]
        self.assertIsNone(normalize(raw, NOW))

    def test_duplicate_concurrent_hooks(self):
        event = normalize(hook(), NOW)

        def write(_):
            with closing(connect()) as db, db:
                append(db, event)

        with ThreadPoolExecutor(max_workers=5) as pool:
            list(pool.map(write, range(12)))
        with closing(connect()) as db:
            self.assertEqual(recent(db), [event])

    def test_import_atomic_and_allowlist(self):
        event = normalize(hook(), NOW)
        path = Path(self.tmp.name) / "import.jsonl"
        path.write_text(
            json.dumps(event) + "\n" + json.dumps(dict(event, prompt="synthetic"))
        )
        with self.assertRaises(ValueError):
            app.import_file(path)
        with closing(connect()) as db:
            self.assertEqual(recent(db), [])

    def test_snapshot(self):
        thread = {
            "id": "sample",
            "updatedAt": NOW,
            "cwd": "/private/atlas",
            "preview": "SYNTHETIC_PRIVATE_TEXT",
        }
        for kind, flags, expected in [
            ("active", ["waitingOnApproval"], "approval"),
            ("active", ["waitingOnUserInput"], "reply"),
            ("active", [], "running"),
            ("active", ["futureFlag"], "unknown"),
            ("notLoaded", [], None),
            ("idle", [], None),
        ]:
            with self.subTest(kind=kind, flags=flags):
                events = list(
                    project_thread(
                        dict(thread, status={"type": kind, "activeFlags": flags}), NOW
                    )
                )
                self.assertEqual(events[0]["kind"], "seen")
                self.assertEqual(
                    events[1]["state"] if len(events) > 1 else None, expected
                )
                self.assertNotIn("SYNTHETIC_PRIVATE_TEXT", json.dumps(events))

    def test_static_and_host_boundary(self):
        for path in app.ASSETS:
            self.assertEqual(app.response(path, "127.0.0.1:8765", 8765, "off")[0], 200)
        self.assertEqual(
            app.response("/api/feed", "example.net:8765", 8765, "off")[0], 403
        )
        self.assertEqual(
            app.response("/../../test", "127.0.0.1:8765", 8765, "off")[0], 404
        )
        payload = json.loads(
            app.response("/api/feed", "127.0.0.1:8765", 8765, "off")[2]
        )
        self.assertEqual(payload, {"v": 1, "events": [], "collector": "off"})

    def test_offline_build(self):
        page = Path(self.tmp.name) / "board.html"
        build(page)
        html = page.read_text()
        self.assertNotIn("<script src=", html)
        self.assertNotIn('rel="stylesheet"', html)

    def test_hook_entrypoint_output(self):
        for name, stdout in [("Stop", "{}"), ("UserPromptSubmit", "")]:
            p = subprocess.run(
                [
                    os.sys.executable,
                    str(app.ROOT / "plugins/dashboard-hooks/hooks/observe.py"),
                ],
                input=json.dumps(hook(name)),
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(p.stdout.strip(), stdout)
            self.assertFalse(p.stderr)

    def test_timestamp_contract(self):
        for value in [True, -1, 999999999999, float("nan")]:
            with self.assertRaises(ValueError):
                checked(dict(normalize(hook(), NOW), at=value))
