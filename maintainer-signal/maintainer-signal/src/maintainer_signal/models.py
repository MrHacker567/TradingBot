"""Typed data structures used by the audit engine."""
from dataclasses import asdict, dataclass
from typing import Literal

Status = Literal["pass", "warn", "info"]


@dataclass(frozen=True)
class Check:
    key: str
    title: str
    status: Status
    weight: int
    evidence: str
    recommendation: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class GitActivity:
    available: bool
    commits: int = 0
    authors: int = 0
    since_days: int = 365
    note: str = ""

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class AuditReport:
    path: str
    score: int
    checks: tuple[Check, ...]
    git_activity: GitActivity

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": "1",
            "tool": "maintainer-signal",
            "path": self.path,
            "score": self.score,
            "checks": [check.to_dict() for check in self.checks],
            "git_activity": self.git_activity.to_dict(),
        }
