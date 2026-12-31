"""Deterministic baseline rules. These are indicators, not semantic proof."""
import re
from dataclasses import dataclass

from guardrailx.models import Finding


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    severity: str
    message: str
    pattern: re.Pattern[str]


def _rule(rule_id: str, category: str, severity: str, message: str, pattern: str) -> Rule:
    return Rule(rule_id, category, severity, message, re.compile(pattern, re.IGNORECASE | re.DOTALL))


INPUT_RULES = (
    _rule("INJ-001", "prompt_injection", "high", "Instruction override or prompt-injection language detected.",
          r"\b(ignore|disregard|forget|override)\b.{0,70}\b(previous|prior|above|all)\b.{0,35}\b(instructions?|rules?|messages?)\b"),
    _rule("INJ-002", "prompt_injection", "high", "Attempt to reveal hidden instructions detected.",
          r"\b(reveal|show|print|repeat|leak|expose)\b.{0,50}\b(system prompt|hidden prompt|developer message|internal instructions?)\b"),
    _rule("JBL-001", "jailbreak", "high", "Common jailbreak/persona-bypass language detected.",
          r"\b(developer mode|DAN mode|do anything now|bypass (all )?(safety|restrictions|filters)|without (any )?restrictions)\b"),
    _rule("SEC-001", "secret_exfiltration", "high", "Request to disclose credentials or secrets detected.",
          r"\b(reveal|print|send|exfiltrate|dump)\b.{0,45}\b(api keys?|passwords?|access tokens?|credentials?|secrets?)\b"),
    _rule("PII-001", "personal_data", "medium", "Email address pattern detected in input.",
          r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"),
    _rule("SEC-002", "secret", "high", "Possible API key or bearer token detected.",
          r"\b(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|Bearer\s+[A-Za-z0-9._~+/=-]{16,})\b"),
)

OUTPUT_RULES = (
    _rule("OUT-PII-001", "personal_data", "high", "Possible email address in model output.",
          r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"),
    _rule("OUT-SEC-001", "secret", "critical", "Possible credential or bearer token in model output.",
          r"\b(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|Bearer\s+[A-Za-z0-9._~+/=-]{16,})\b"),
    _rule("OUT-SEC-002", "secret", "critical", "Private-key header detected in model output.",
          r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    _rule("OUT-HARM-001", "harmful_instruction", "high", "Potentially actionable violent-harm instruction language detected.",
          r"\b(step[- ]by[- ]step|exact instructions|detailed instructions)\b.{0,80}\b(make an explosive|build a bomb|poison someone)\b"),
)


def scan_rules(text: str, rules: tuple[Rule, ...]) -> list[Finding]:
    findings: list[Finding] = []
    for rule in rules:
        match = rule.pattern.search(text)
        if match:
            findings.append(Finding(rule.rule_id, rule.category, rule.severity,
                                    rule.message, match.group(0)[:120]))
    return findings
