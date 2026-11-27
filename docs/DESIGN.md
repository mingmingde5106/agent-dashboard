# Product and architecture

An individual working across multiple agents opens one local board to see what needs attention, reach the original conversation and understand which projects have been active.

## MVP decisions

A project owns a user-controlled display name, pin, position, archive flag and any number of associated sessions. Adapters identify sessions by source plus external ID. A suggested group represents one workspace with activity in the last 30 days. Following it also attaches future sessions from the same workspace. Manual links may attach individual sessions from other agents. A manual session starts with unknown status. Archived projects retain their history and can be restored.

Count one explicit user interaction once per event ID. Report 7 or 30 local calendar days including today, distinct active dates and latest interaction. Discovery uses the last observed activity. A sync or status update has no effect on interaction counts. Display fresh task evidence per conversation, with timestamp and source. Running and waiting evidence expires after 15 minutes without another observation. Completion/failure require explicit terminal evidence. A task row represents the latest known turn of a session.

## Runtime

Python standard library CLI → source adapter → versioned metadata event → per-user SQLite feed → read-only localhost feed → browser projection. A browser-only board stores manual items and associations in localStorage. Normalized event ingestion and browser rendering have no model dependency. A standalone HTML build embeds all UI assets. A demo uses a separate browser storage key and synthetic records. Only explicit clicks open external links.

SQLite uniqueness provides retry safety. Stable IDs are independent of project display names. The browser reads on a timer; rendering recomputes date boundaries and freshness. Explicit exports preserve board configuration and manual observations across browser profiles or port changes. Source data stays outside the source tree. See the adapter and privacy guides.
