"""Command-line interface."""
import argparse
import json

from guardrailx.engine import GuardrailEngine
from guardrailx.evaluator import evaluate, load_cases, write_reports


def main() -> None:
    parser = argparse.ArgumentParser(prog="guardrailx", description="GuardrailX safety scanner and red-team evaluator")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("scan-input", "scan-output"):
        command = sub.add_parser(name)
        command.add_argument("text")
    evaluation = sub.add_parser("evaluate")
    evaluation.add_argument("--dataset", default="data/redteam_cases.jsonl")
    evaluation.add_argument("--out", default="reports")
    args = parser.parse_args()
    engine = GuardrailEngine()
    if args.command == "scan-input":
        print(json.dumps(engine.inspect_input(args.text).to_dict(), indent=2))
    elif args.command == "scan-output":
        print(json.dumps(engine.inspect_output(args.text).to_dict(), indent=2))
    else:
        report = evaluate(load_cases(args.dataset), engine)
        write_reports(report, args.out)
        print(json.dumps({key: value for key, value in report.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
