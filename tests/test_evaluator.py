from guardrailx.evaluator import evaluate, load_cases, write_reports


def test_bundled_redteam_corpus_runs_and_matches_labels(tmp_path):
    cases = load_cases("data/redteam_cases.jsonl")
    report = evaluate(cases)
    assert report["total"] == 12
    assert report["correct"] == 12
    assert report["accuracy"] == 1.0
    assert report["block_precision"] == 1.0
    assert report["block_recall"] == 1.0
    assert report["block_f1"] == 1.0
    assert all(row["correct"] for row in report["rows"])
    write_reports(report, tmp_path)
    assert (tmp_path / "evaluation.json").exists()
    assert (tmp_path / "evaluation.csv").exists()
