from pathlib import Path
from typing import Dict, List


class ShortTermMemory:
    """Manages the active context window by trimming older messages."""

    def __init__(self, max_tokens: int = 1024):
        self.max_tokens = max_tokens
        self.messages: List[Dict[str, str]] = []

    def add_message(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        self._trim_if_needed()

    def _trim_if_needed(self) -> None:
        total_tokens = sum(len(m["content"]) // 4 for m in self.messages)
        while total_tokens > self.max_tokens and len(self.messages) > 1:
            if self.messages[0]["role"] != "system":
                self.messages.pop(0)
            else:
                self.messages.pop(1)
            total_tokens = sum(len(m["content"]) // 4 for m in self.messages)


class ProgressNotes:
    """Externalizes state to progress.md using the write-and-recite pattern."""

    def __init__(self, path: str | Path = "progress.md"):
        self.path = Path(path)

    def write(self, note: str) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(f"- {note}\n")

    def recite(self, history: List[Dict[str, str]]) -> List[Dict[str, str]]:
        notes = (
            self.path.read_text(encoding="utf-8")
            if self.path.exists()
            else "(nothing recorded yet)"
        )
        reminder = {
            "role": "user",
            "content": "Progress so far and remaining work, from progress.md:\n" + notes,
        }
        return history + [reminder]
