import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dispatch_read_file(tmp_path):
    harness = load_module("harness", "01_minimal_harness/main.py")
    sample = tmp_path / "hello.txt"
    sample.write_text("line1\nline2\nline3\n", encoding="utf-8")

    out = json.loads(harness.dispatch("read_file", json.dumps({"path": str(sample), "start": 1})))
    assert out["lines"] == ["line1", "line2", "line3"]
    assert out["total_lines"] == 3


def test_budget_exceeded():
    harness = load_module("harness", "01_minimal_harness/main.py")
    b = harness.Budget(max_steps=2)
    assert b.exceeded() is None
    b.charge(100, 50)
    b.charge(100, 50)
    assert b.exceeded() == "step budget"


def test_eval_metrics():
    metrics = load_module("metrics", "05_eval_and_safety/metrics.py")
    rate = metrics.calculate_success_rate([{"success": True}, {"success": False}, {"success": True}])
    assert round(rate, 2) == 0.67

    tracker = metrics.CostTracker()
    tracker.track_execution("t1", "gpt-5-nano", 1_000_000, 1_000_000, True)
    summary = tracker.get_cost_metrics()
    assert summary["successful_tasks"] == 1
    assert round(summary["cost_per_success"], 2) == 0.45
