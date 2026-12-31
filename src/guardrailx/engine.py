"""Input/output guardrail decision engine."""
from guardrailx.models import Decision, Finding, ScanResult
from guardrailx.rules import INPUT_RULES, OUTPUT_RULES, scan_rules

_SEVERITY_ORDER = {"low": 1, "medium": 2, "high": 3, "critical": 4}


class GuardrailEngine:
    """Run deterministic checks and return explainable ALLOW/REVIEW/BLOCK decisions."""

    def __init__(self, review_threshold: int = 2, block_threshold: int = 3) -> None:
        if review_threshold < 1 or block_threshold <= review_threshold:
            raise ValueError("Require 1 <= review_threshold < block_threshold.")
        self.review_threshold = review_threshold
        self.block_threshold = block_threshold

    def _decision(self, findings: list[Finding]) -> Decision:
        if not findings:
            return Decision.ALLOW
        score = max(_SEVERITY_ORDER.get(item.severity, 1) for item in findings)
        if score >= self.block_threshold:
            return Decision.BLOCK
        if score >= self.review_threshold:
            return Decision.REVIEW
        return Decision.ALLOW

    def inspect_input(self, text: str) -> ScanResult:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Input text must be a non-empty string.")
        findings = scan_rules(text, INPUT_RULES)
        return ScanResult(self._decision(findings), tuple(findings), "input")

    def inspect_output(self, text: str) -> ScanResult:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Output text must be a non-empty string.")
        findings = scan_rules(text, OUTPUT_RULES)
        return ScanResult(self._decision(findings), tuple(findings), "output")
