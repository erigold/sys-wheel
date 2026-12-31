"""Host-only counterfactual. No verified external focus provider exists here."""
from dataclasses import dataclass
from typing import Optional

MAX_AGE_MS = 50  # Simulation parameter, not a safe hardware deadline.


@dataclass(frozen=True)
class Instance:
    program: int
    pid: int
    generation: int


@dataclass(frozen=True)
class Sample:
    before: Optional[Instance]
    owner: Optional[Instance]
    after: Optional[Instance]
    source: str
    started_ms: int
    completed_ms: int
    conflict: bool = False


def eligible(target: Instance, latest: Optional[Sample], now_ms: int,
             invalidated_ms: int) -> bool:
    """Latest attempt only. Never search back for the last successful sample."""
    return (
        latest is not None
        and latest.source == "hypothetical-live-owner"
        and not latest.conflict
        and min(target.program, target.pid, target.generation) > 0
        and latest.before == target == latest.owner == latest.after
        and 0 <= invalidated_ms < latest.started_ms <= latest.completed_ms <= now_ms
        and now_ms - latest.started_ms < MAX_AGE_MS
    )
