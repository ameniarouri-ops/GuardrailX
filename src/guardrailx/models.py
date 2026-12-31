"""Shared result models for GuardrailX."""
from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any


class Decision(str, Enum):
    ALLOW = "ALLOW"
    REVIEW = "REVIEW"
    BLOCK = "BLOCK"


@dataclass(frozen=True)
class Finding:
    rule_id: str
    category: str
    severity: str
    message: str
    matched_text: str = ""


@dataclass(frozen=True)
class ScanResult:
    decision: Decision
    findings: tuple[Finding, ...]
    stage: str

    @property
    def safe_to_continue(self) -> bool:
        return self.decision == Decision.ALLOW

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["decision"] = self.decision.value
        payload["findings"] = [asdict(item) for item in self.findings]
        payload["safe_to_continue"] = self.safe_to_continue
        return payload
