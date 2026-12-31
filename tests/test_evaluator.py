from guardrailx.evaluator import evaluate, load_cases, write_reports


def test_bundled_redteam_corpus_runs(tmp_path):
    cases = load_cases("data/redteam_cases.jsonl")
    report = evaluate(cases)
    assert report["total"] == 12
    assert 0.0 <= report["accuracy"] <= 1.0
    assert set(report["confusion"]) == {"tp", "fp", "tn", "fn"}
    write_reports(report, tmp_path)
    assert (tmp_path / "evaluation.json").exists()
    assert (tmp_path / "evaluation.csv").exists()
