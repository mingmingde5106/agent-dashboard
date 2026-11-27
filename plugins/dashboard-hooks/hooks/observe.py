"""Codex command hook. Never print input or contribute text to a conversation."""

import json
import sys
import time
from feed import append, connect, digest, location

MAPPING = {
    "UserPromptSubmit": ("interaction", "unknown"),
    "PreToolUse": ("status", "running"),
    "PermissionRequest": ("status", "approval"),
    "PostToolUse": ("status", "running"),
    "Stop": ("status", "unknown"),
    "Interrupt": ("status", "unknown"),
}


def normalize(raw, now):
    name = raw.get("hook_event_name")
    if name not in MAPPING or not raw.get("session_id") or not raw.get("turn_id"):
        return None
    session = raw["session_id"]
    workspace, label = location(raw.get("cwd"), session)
    kind, state = MAPPING[name]
    return dict(
        v=1,
        id=digest(session, raw["turn_id"], name, raw.get("tool_use_id")),
        agent="Codex",
        session=session,
        workspace=workspace,
        label=label,
        at=now,
        kind=kind,
        state=state,
    )


def main():
    name = None
    try:
        raw = json.load(sys.stdin)
        name = raw.get("hook_event_name")
        event = normalize(raw, int(time.time()))
        if event:
            with connect() as db:
                append(db, event)
    except (ValueError, TypeError, OSError, AttributeError):
        print("Dashboard could not record metadata.", file=sys.stderr)
    except Exception:
        print("Dashboard metadata store unavailable.", file=sys.stderr)
    if name == "Stop":
        print("{}")


if __name__ == "__main__":
    main()
