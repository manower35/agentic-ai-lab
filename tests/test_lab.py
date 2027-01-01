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


def test_memory_and_progress(tmp_path):
    mem_mod = load_module("memory", "02_memory_and_context/memory.py")
    stm = mem_mod.ShortTermMemory(max_tokens=10)
    stm.add_message("system", "sys")
    stm.add_message("user", "a" * 40)
    stm.add_message("assistant", "b" * 40)
    assert stm.messages[0]["role"] == "system"
    assert len(stm.messages) == 2

    notes = mem_mod.ProgressNotes(tmp_path / "progress.md")
    notes.write("Completed step 1")
    recited = notes.recite([])
    assert "Completed step 1" in recited[-1]["content"]


def test_mcp_path_validation(tmp_path):
    mcp_mod = load_module("mcp_server", "03_mcp_tool_server/server.py")
    sample = tmp_path / "doc.txt"
    sample.write_text("hello mcp", encoding="utf-8")
    out = json.loads(mcp_mod.read_safe_file("doc.txt", allowed_base=str(tmp_path)))
    assert out["lines"] == ["hello mcp"]

    try:
        mcp_mod.validate_file_path("../secret.txt", allowed_base=str(tmp_path))
        assert False, "Expected ValueError for directory traversal"
    except ValueError:
        pass


def test_a2a_discovery():
    a2a_mod = load_module("discovery", "04_a2a_multi_agent/discovery.py")
    agent = a2a_mod.evaluate_agents(
        a2a_mod.SAMPLE_AGENT_CARDS,
        required_skills=["research_topic"],
        required_caps={"streaming": True},
    )
    assert agent is not None
    assert agent["name"] == "ResearcherAgent"


def test_eval_metrics():
    metrics = load_module("metrics", "05_eval_and_safety/metrics.py")
    rate = metrics.calculate_success_rate([{"success": True}, {"success": False}, {"success": True}])
    assert round(rate, 2) == 0.67

    tracker = metrics.CostTracker()
    tracker.track_execution("t1", "gpt-5-nano", 1_000_000, 1_000_000, True)
    summary = tracker.get_cost_metrics()
    assert summary["successful_tasks"] == 1
    assert round(summary["cost_per_success"], 2) == 0.45


def test_reliability_patterns():
    import asyncio

    rel = load_module("reliability", "06_distributed_reliability/reliability.py")
    cb = rel.SimpleCircuitBreaker(failure_threshold=2)

    async def always_fail():
        raise ValueError("boom")

    for _ in range(2):
        try:
            asyncio.run(cb.call(always_fail))
        except ValueError:
            pass
    assert cb.state == "OPEN"

    store = rel.IdempotencyStore()
    calls = 0

    async def work():
        nonlocal calls
        calls += 1
        return "done"

    assert asyncio.run(store.run_once("key-1", work)) == "done"
    assert asyncio.run(store.run_once("key-1", work)) == "done"
    assert calls == 1
