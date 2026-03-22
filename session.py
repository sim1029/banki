from __future__ import annotations


class SessionTracker:
    """Tracks cards answered in the current review session and detects milestones."""

    def __init__(self) -> None:
        self._count: int = 0
        self._milestone_achieved: int = 0

    @property
    def count(self) -> int:
        return self._count

    def increment_and_check(self, milestones: list[int]) -> int | None:
        """Increment the counter and return the milestone crossed, or None."""
        self._count += 1
        for m in sorted(milestones):
            if self._count >= m > self._milestone_achieved:
                self._milestone_achieved = m
                return m
        return None

    def reset(self) -> None:
        self._count = 0
        self._milestone_achieved = 0


tracker = SessionTracker()
