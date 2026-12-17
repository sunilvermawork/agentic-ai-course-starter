"""Short-term memory — Day 4.

A buffer of the last N user+assistant turns, given to the LLM so the bot can handle
follow-ups like "How long did it take?" after a project question.
No persistence to disk — this is in-process only (one buffer per agent).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from app.config import CONFIG

# Long answers are clipped before they go into memory: the history is there to resolve
# "it" / "that project", not to be re-read in full, and it costs prompt tokens on CPU.
MAX_CHARS = 600


def _clip(text: str, limit: int = MAX_CHARS) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


@dataclass
class ConversationMemory:
    """Rolling buffer of the last `max_turns` (user, assistant) pairs."""

    max_turns: int = CONFIG.history_turns
    _buf: deque[dict] = field(default_factory=deque)

    def add_user(self, text: str) -> None:
        self._buf.append({"role": "user", "content": _clip(text)})

    def add_assistant(self, text: str) -> None:
        """Append the reply, then drop the oldest messages beyond 2 * max_turns.

        A "turn" is one user message + one assistant reply, so trimming to an even
        count keeps pairs together.
        """
        self._buf.append({"role": "assistant", "content": _clip(text)})
        while len(self._buf) > 2 * max(self.max_turns, 0):
            self._buf.popleft()

    def add_turn(self, user: str, assistant: str) -> None:
        self.add_user(user)
        self.add_assistant(assistant)

    def history(self) -> list[dict]:
        """Return the buffer (oldest first) as a list[dict] for prompt assembly."""
        return list(self._buf)

    def clear(self) -> None:
        self._buf.clear()

    def __len__(self) -> int:
        return len(self._buf) // 2
