"""Local metadata event contract shared by the CLI and standalone hook."""

import hashlib
import json
import os
import re
import sqlite3
import time
from pathlib import Path

STATES = {"running", "approval", "reply", "completed", "failed", "unknown"}
FIELDS = {"v", "id", "agent", "session", "workspace", "label", "at", "kind", "state"}
ID = re.compile(r"[A-Za-z0-9_.:@-]{1,160}\Z")


def digest(*parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[
        :32
    ]


def location(cwd, session):
    if not cwd:
        return "thread-" + digest(session), "Codex"
    path = Path(cwd)
    return digest(str(path)), (path.name or "Workspace")[:100]


def checked(event):
    if (
        not isinstance(event, dict)
        or set(event) != FIELDS
        or type(event["v"]) != int
        or event["v"] != 1
    ):
        raise ValueError("Invalid v1 fields")
    for key in ("id", "agent", "session", "workspace"):
        if not isinstance(event[key], str) or not ID.fullmatch(event[key]):
            raise ValueError("Invalid identifier")
    if not isinstance(event["label"], str) or not 0 < len(event["label"]) <= 100:
        raise ValueError("Invalid workspace label")
    if type(event["at"]) != int or not 0 < event["at"] <= int(time.time()) + 5:
        raise ValueError("Invalid timestamp")
    if (
        event["kind"] not in ("seen", "interaction", "status")
        or event["state"] not in STATES
    ):
        raise ValueError("Invalid event kind or state")
    return event


def db_path():
    root = os.getenv("AGENT_DASHBOARD_HOME") or Path.home() / ".agent-dashboard"
    return Path(root) / "feed.sqlite3"


def connect():
    path = db_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    os.close(descriptor)
    db = sqlite3.connect(path, timeout=5)
    db.execute(
        "CREATE TABLE IF NOT EXISTS events(agent TEXT,id TEXT,at INTEGER,payload TEXT,PRIMARY KEY(agent,id))"
    )
    return db


def append(db, event):
    checked(event)
    db.execute(
        "INSERT OR IGNORE INTO events VALUES (?,?,?,?)",
        (
            event["agent"],
            event["id"],
            event["at"],
            json.dumps(event, ensure_ascii=False),
        ),
    )


def recent(db):
    # Keep latest state, interaction and workspace observation even outside the window.
    cutoff = int(time.time()) - 32 * 86400
    rows = db.execute(
        """
        SELECT payload FROM (
          SELECT payload, at, rowid, row_number() OVER (
            PARTITION BY agent,json_extract(payload,'$.session'),json_extract(payload,'$.kind')
            ORDER BY at DESC,rowid DESC) AS rank FROM events)
        WHERE at >= ? OR rank=1 ORDER BY at,rowid
    """,
        (cutoff,),
    )
    return [json.loads(row[0]) for row in rows]
