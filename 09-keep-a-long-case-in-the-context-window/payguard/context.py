"""A small context engine: an estimated token budget, compaction, and case memory on disk."""
import json, re
from pathlib import Path
from typing import Callable


def count_tokens(messages: list[dict]) -> int:
    """A dependency-free estimate for teaching. It is not a provider's billing count."""
    text = json.dumps(messages, ensure_ascii=False, separators=(",", ":"))
    return max(1, int(len(re.findall(r"\w+|[^\w\s]", text)) * 1.15))


class CaseMemory:
    """Durable facts about a case, kept outside the conversation, loaded into every new one."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def facts(self) -> list[str]:
        return [l[2:] for l in self.path.read_text().splitlines() if l.startswith("- ")] if self.path.exists() else []

    def remember(self, fact: str) -> str:
        fact = " ".join(fact.split())
        if fact in self.facts():
            return f"already in case memory: {fact}"
        with self.path.open("a") as f:
            f.write(f"- {fact}\n")
        return f"saved to case memory: {fact}"

    def hydrate(self, system: str) -> str:
        facts = self.facts()
        return system + ("\n\nCASE MEMORY (durable facts, not a transcript):\n" + "\n".join("- " + f for f in facts) if facts else "")


class ContextEngine:
    def __init__(self, summarize: Callable[[list[dict]], str], compact_at: int = 1200, keep_recent: int = 6):
        self.summarize, self.compact_at, self.keep_recent = summarize, compact_at, keep_recent
        self.compactions = 0

    def fit(self, messages: list[dict], log: Callable = print) -> list[dict]:
        before = count_tokens(messages)
        if before <= self.compact_at or len(messages) <= self.keep_recent + 2:
            log(f"CONTEXT: ~{before} tokens in {len(messages)} messages")
            return messages
        compacted = self.compact(messages)
        self.compactions += 1
        log(f"COMPACTION: ~{before} -> ~{count_tokens(compacted)} tokens; the last {len(compacted) - 2} messages kept word for word")
        return compacted

    def compact(self, messages: list[dict]) -> list[dict]:
        system, split = messages[0], len(messages) - self.keep_recent
        # A tool result belongs to the assistant message that asked for it. Never cut between them.
        while split > 1 and messages[split]["role"] == "tool":
            split -= 1
        old, recent = messages[1:split], messages[split:]
        if not old:
            return messages
        request = next(m for m in old if m["role"] == "user" and not m["content"].startswith("[Summary"))
        summary = {"role": "user", "content": "[Summary of earlier work]\n" + self.summarize(old)}
        return [system, request, summary, *recent] if request not in recent else [system, summary, *recent]
