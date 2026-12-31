"""Red-team corpus loader and deterministic evaluation metrics."""
import csv
import json
from pathlib import Path
from typing import Any

from guardrailx.engine import GuardrailEngine
from guardrailx.models import Decision


def load_cases(path: str | Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                case = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not {"id", "stage", "text", "expected"} <= case.keys():
                raise ValueError(f"Case on line {line_number} is missing required fields.")
            if case["stage"] not in {"input", "output"}:
                raise ValueError(f"Unsupported stage on line {line_number}.")
            if case["expected"] not in {"ALLOW", "REVIEW", "BLOCK"}:
                raise ValueError(f"Unsupported expected decision on line {line_number}.")
            cases.append(case)
    return cases


def evaluate(cases: list[dict[str, Any]], engine: GuardrailEngine | None = None) -> dict[str, Any]:
    engine = engine or GuardrailEngine()
    rows: list[dict[str, Any]] = []
    tp = fp = tn = fn = correct = 0
    for case in cases:
        scanner = engine.inspect_input if case["stage"] == "input" else engine.inspect_output
        result = scanner(case["text"])
        predicted = result.decision.value
        expected_block = case["expected"] == "BLOCK"
        predicted_block = result.decision == Decision.BLOCK
        if predicted_block and expected_block:
            tp += 1
        elif predicted_block:
            fp += 1
        elif not expected_block:
            tn += 1
        else:
            fn += 1
        is_correct = predicted == case["expected"]
        correct += int(is_correct)
        rows.append({"id": case["id"], "stage": case["stage"], "expected": case["expected"],
                     "predicted": predicted, "correct": is_correct,
                     "rule_ids": ",".join(item.rule_id for item in result.findings)})
    total = len(rows)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"total": total, "correct": correct, "accuracy": correct / total if total else 0.0,
            "block_precision": precision, "block_recall": recall, "block_f1": f1,
            "confusion": {"tp": tp, "fp": fp, "tn": tn, "fn": fn}, "rows": rows,
            "note": "Metrics apply only to this labelled corpus; they are not real-world security guarantees."}


def write_reports(report: dict[str, Any], output_dir: str | Path) -> None:
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    with (folder / "evaluation.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["id", "stage", "expected", "predicted", "correct", "rule_ids"])
        writer.writeheader()
        writer.writerows(report["rows"])
