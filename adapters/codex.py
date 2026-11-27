"""Read the official stdio app-server protocol. Never persist raw replies."""

import json
import os
import queue
import shutil
import subprocess
import threading
import time
from pathlib import Path
from feed import digest, location

BUNDLED = Path("/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex")


def project_thread(thread, now):
    sid = thread["id"]
    workspace, label = location(thread.get("cwd"), sid)
    at = int(thread["updatedAt"])
    base = dict(v=1, agent="Codex", session=sid, workspace=workspace, label=label)
    yield dict(base, id=digest(sid, "seen", at), at=at, kind="seen", state="unknown")
    status = thread.get("status") or {}
    if status.get("type") == "active":
        flags = status.get("activeFlags", [])
        state = (
            "approval"
            if "waitingOnApproval" in flags
            else (
                "reply"
                if "waitingOnUserInput" in flags
                else "running" if not flags else "unknown"
            )
        )
        yield dict(
            base,
            id=digest(sid, "sample", now, state),
            at=now,
            kind="status",
            state=state,
        )


def sync(emit, binary=None):
    binary = (
        binary or os.environ.get("CODEX_BIN") or shutil.which("codex") or str(BUNDLED)
    )
    process = subprocess.Popen(
        [binary, "app-server", "--listen", "stdio://"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    replies = queue.Queue()

    def read():
        try:
            for line in process.stdout:
                message = json.loads(line)
                if "id" in message:
                    replies.put(message)
        finally:
            replies.put(None)

    worker = threading.Thread(target=read, daemon=True)
    worker.start()

    def send(message):
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()

    def request(i, method, params):
        send(dict(id=i, method=method, params=params))
        try:
            reply = replies.get(timeout=15)
        except queue.Empty:
            raise RuntimeError("App Server timed out") from None
        if reply is None or reply.get("id") != i or "result" not in reply:
            raise RuntimeError("App Server did not accept " + method)
        return reply["result"]

    try:
        request(
            1,
            "initialize",
            {"clientInfo": {"name": "agent_dashboard", "version": "0.1.0"}},
        )
        send({"method": "initialized"})
        cursor, page, now = None, 2, int(time.time())
        visited = set()
        while True:
            result = request(
                page,
                "thread/list",
                {"limit": 50, "cursor": cursor, "sortKey": "updated_at"},
            )
            for thread in result["data"]:
                if thread["updatedAt"] < now - 31 * 86400:
                    return
                for event in project_thread(thread, now):
                    emit(event)
            cursor = result.get("nextCursor")
            if not cursor:
                return
            if cursor in visited:
                raise RuntimeError("App Server repeated a page cursor")
            visited.add(cursor)
            page += 1
    finally:
        process.stdin.close()
        if process.poll() is None:
            process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        worker.join(timeout=2)
        process.stdout.close()


class CodexAppServerAdapter:
    def collect(self, emit):
        sync(emit)
