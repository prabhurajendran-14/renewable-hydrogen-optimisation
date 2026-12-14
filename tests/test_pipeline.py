import json

from main import run_analysis


def test_end_to_end_run_writes_all_outputs(tmp_path):
    summary = run_analysis(tmp_path)

    for name in (
        "schedule_results.csv",
        "lambda_sensitivity.csv",
        "strategy_metrics.csv",
        "assumptions.json",
        "summary.json",
        "figures/schedule_comparison.png",
        "figures/tradeoff_curve.png",
        "figures/cost_comparison.png",
    ):
        assert (tmp_path / name).exists(), name

    assert set(summary["strategies"]) == {
        "Naive baseline",
        "Ramp-limited baseline",
        "Smoothness optimised",
        "Cost-aware optimised",
    }
    assert json.loads((tmp_path / "summary.json").read_text())["chosen_lambda"] == 0.005
