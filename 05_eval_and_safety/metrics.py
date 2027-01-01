import time
from typing import Dict, List


def calculate_success_rate(task_results: List[Dict]) -> float:
    """Calculate success rate across agent task evaluations."""
    if not task_results:
        return 0.0
    successful = sum(1 for r in task_results if r["success"])
    return successful / len(task_results)


class CostTracker:
    """Track token usage and cost per successful task."""

    COSTS_PER_MILLION_TOKENS = {
        "gpt-5-input": 1.25,
        "gpt-5-output": 10.00,
        "gpt-5-nano-input": 0.05,
        "gpt-5-nano-output": 0.40,
    }

    def __init__(self):
        self.executions = []

    def track_execution(
        self, task_id: str, model: str, input_tokens: int, output_tokens: int, success: bool
    ) -> None:
        input_cost = (input_tokens / 1_000_000) * self.COSTS_PER_MILLION_TOKENS[f"{model}-input"]
        output_cost = (output_tokens / 1_000_000) * self.COSTS_PER_MILLION_TOKENS[f"{model}-output"]
        self.executions.append({
            "task_id": task_id,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_cost_usd": input_cost + output_cost,
            "success": success,
            "timestamp": time.time(),
        })

    def get_cost_metrics(self) -> Dict:
        total_cost = sum(e["total_cost_usd"] for e in self.executions)
        successful_tasks = sum(1 for e in self.executions if e["success"])
        return {
            "total_cost_usd": total_cost,
            "total_tasks": len(self.executions),
            "successful_tasks": successful_tasks,
            "cost_per_success": (
                total_cost / successful_tasks if successful_tasks > 0 else float("inf")
            ),
        }
