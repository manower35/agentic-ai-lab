import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

TOOLS = [
    {
        "type": "function",
        "name": "read_file",
        "description": "Return up to 100 lines of a text file, starting at line `start`.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "start": {"type": "integer", "minimum": 1},
            },
            "required": ["path", "start"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]


@dataclass
class Budget:
    """Enforces step, token, cost, and wall-clock limits in the harness."""
    max_steps: int = 20
    max_tokens: int = 200_000
    max_cost_usd: float = 1.00
    max_seconds: float = 300.0
    price_in: float = 1.25
    price_out: float = 10.00
    steps: int = 0
    tokens: int = 0
    cost_usd: float = 0.0
    started: float = field(default_factory=time.monotonic)

    def charge(self, input_tokens: int, output_tokens: int) -> None:
        self.steps += 1
        self.tokens += input_tokens + output_tokens
        self.cost_usd += (
            input_tokens * self.price_in + output_tokens * self.price_out
        ) / 1_000_000

    def exceeded(self) -> str | None:
        if self.steps >= self.max_steps:
            return "step budget"
        if self.tokens >= self.max_tokens:
            return "token budget"
        if self.cost_usd >= self.max_cost_usd:
            return "cost budget"
        if time.monotonic() - self.started >= self.max_seconds:
            return "wall-clock budget"
        return None


def dispatch(name: str, arguments: str) -> str:
    """Execute a tool call and return a JSON observation string."""
    args = json.loads(arguments)
    if name == "read_file":
        try:
            lines = Path(args["path"]).read_text(encoding="utf-8").splitlines()
        except OSError as e:
            return json.dumps({"error": f"cannot read {args['path']}: {e.strerror}"})
        window = lines[args["start"] - 1 : args["start"] + 99]
        return json.dumps({"lines": window, "total_lines": len(lines)})
    return json.dumps({"error": f"unknown tool {name}"})


def run(task: str, model: str = "gpt-4o-mini") -> str:
    """Minimal agent execution loop with budget enforcement."""
    client = OpenAI()
    budget = Budget()
    history = [{"role": "user", "content": task}]
    system = "You are a helpful coding agent. Gather facts with tools before answering."

    while not (reason := budget.exceeded()):
        response = client.responses.create(
            model=model,
            instructions=system,
            tools=TOOLS,
            input=history,
            store=False,
        )
        if response.usage:
            budget.charge(response.usage.input_tokens, response.usage.output_tokens)

        history += response.output
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return response.output_text

        for call in calls:
            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": dispatch(call.name, call.arguments),
            })

    return f"stopped: {reason} exceeded"


if __name__ == "__main__":
    print(run("Read README.md starting at line 1 and summarize what this repo is."))
