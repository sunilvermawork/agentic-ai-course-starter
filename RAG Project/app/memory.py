"""Short-term memory — Day 4 TODO.

A buffer of the last N user+assistant turns. Prepended to the prompt so the bot
can handle follow-ups like "How long did it take?" after a project question.
No persistence to disk — this is in-process only.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from app.config import CONFIG


@dataclass
class ConversationMemory:
    """Rolling buffer of the last CONFIG.history_turns (user, assistant) pairs."""

    max_turns: int = CONFIG.history_turns
    _buf: deque[dict] = field(default_factory=deque)

    def add_user(self, text: str) -> None:
        """TODO (Day 4): append {"role": "user", "content": text}."""
        raise NotImplementedError

    def add_assistant(self, text: str) -> None:
        """TODO (Day 4): append {"role": "assistant", "content": text}, then trim.

        A "turn" is one user message + one assistant reply. Keep at most
        2 * max_turns messages so you preserve pairs cleanly.
        """
        raise NotImplementedError

    def history(self) -> list[dict]:
        """Return the buffer as a list[dict] for prompt assembly."""
        return list(self._buf)

    def clear(self) -> None:
        self._buf.clear()
