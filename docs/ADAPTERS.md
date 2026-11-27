# Adapter guide

Implement `AgentAdapter.collect(emit)` from adapters/base.py. For each event pass a dictionary to the sink. The CLI uses a SQLite transaction and the same validator for hooks, App Server and JSONL imports. Independent producers can use `python3 dashboard.py import my-events.jsonl`. The examples/events.jsonl fixture intentionally uses historical timestamps; for discovery use the UI demo or a recent observation.

| Field | Contract |
| --- | --- |
| v | Integer 1. Additional keys are rejected. |
| agent, session | Stable source identifier and external conversation/task ID. Their pair identifies a session. |
| id | Stable event ID, unique per agent. Retrying an event uses the same ID. |
| workspace, label | Opaque stable workspace identifier and a short human-readable display name. A folder basename is a label, never a uniqueness key. |
| at | Unix seconds. Use observation time for a sampled status and original event time for interaction history. |
| kind | seen for discovery, interaction for a verified user action, status for a state observation. |
| state | running, approval, reply, completed, failed or unknown. Use unknown whenever the source cannot establish a state. |

Identifiers use letters, numbers and `_.:@-`, up to 160 characters. Labels allow up to 100 characters. One JSON object per line. See examples/events.jsonl for a complete payload.

Group by the source workspace key. An explicit association can attach sessions from different adapters to the same project. Browser bookmarks accept HTTPS URLs and the documented Codex thread deep link. Synthetic or unknown providers can be associated by selecting an existing session under Link session or task. The v1 wire format has no unrestricted URL, prompt or transcript field.

## Source behavior

The App Server adapter pages by updated time, stops at 31 elapsed days, and projects responses before storage. A list update never counts as a prompt. Unknown flags, idle and unloaded threads provide no evidence of success. Hook prompt submission deduplicates on session, turn and event. PermissionRequest and tool progress supply transient status. Stop/Interrupt return unknown. Some environments do not deliver all hook types. Completion or failure can be recorded manually or reported by an adapter with authoritative terminal evidence.

For any new adapter, document source provenance, ordering, retries, visibility and privacy. Add synthetic tests for ambiguous events and partial connectivity.
