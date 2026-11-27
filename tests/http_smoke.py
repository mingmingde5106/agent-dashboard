"""Exercise a listening HTTP server with an isolated database on a dynamic port."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    with subprocess.Popen(
        [sys.executable, str(root / "dashboard.py"), "serve", "--port", "0"],
        stdout=subprocess.PIPE,
        text=True,
        env={**os.environ, "AGENT_DASHBOARD_HOME": tmp},
    ) as service:
        try:
            url = service.stdout.readline().strip()
            assert url.startswith("http://127.0.0.1:")
            with urlopen(url, timeout=4) as page:
                assert page.status == 200 and b"Agent Dashboard" in page.read()
            with urlopen(url + "/api/feed", timeout=4) as api:
                assert json.load(api) == {"v": 1, "events": [], "collector": "off"}
        finally:
            service.terminate()
