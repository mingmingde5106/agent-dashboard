"""Adapters emit v1 metadata events to a sink supplied by the caller."""

from typing import Any, Callable, Dict, Protocol

Sink = Callable[[Dict[str, Any]], None]


class AgentAdapter(Protocol):
    def collect(self, emit: Sink) -> None:
        """Collect observations. Retries must reuse stable event IDs."""
        ...
