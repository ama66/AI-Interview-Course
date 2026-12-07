"""Durable execution in plain Python and SQLite.

A workflow is a sequence of STEPS. A step's output is written to the database when it finishes.
After a crash, the workflow runs again from the top: finished steps return their stored output
instead of running, so the agent picks up exactly where it stopped."""
import json, sqlite3
from pathlib import Path
from typing import Callable

from .loop import SYSTEM
from .tools import Tool, for_model


class SimulatedCrash(Exception):
    """Stands in for the server dying. Raised between an external effect and recording it."""


class Store:
    def __init__(self, path: str | Path):
        self.db = sqlite3.connect(str(path))
        self.db.executescript("""
            create table if not exists steps(workflow text, seq int, name text, output text, primary key(workflow, seq));
            create table if not exists events(id integer primary key, workflow text, seq int, kind text, data text, unique(workflow, seq, kind));
        """)

    def __del__(self):
        self.db.close()

    def get(self, workflow: str, seq: int):
        row = self.db.execute("select output from steps where workflow=? and seq=?", (workflow, seq)).fetchone()
        return None if row is None else json.loads(row[0])

    def put(self, workflow: str, seq: int, name: str, output):
        self.db.execute("insert into steps values(?,?,?,?)", (workflow, seq, name, json.dumps(output)))
        self.db.commit()

    def emit(self, workflow: str, seq: int, kind: str, data: str):
        """Events for the client UI. The unique key means a re-run step cannot emit its event twice."""
        self.db.execute("insert or ignore into events(workflow, seq, kind, data) values(?,?,?,?)", (workflow, seq, kind, data))
        self.db.commit()

    def events(self, workflow: str) -> list[tuple]:
        return self.db.execute("select seq, kind, data from events where workflow=? order by id", (workflow,)).fetchall()


class Workflow:
    def __init__(self, store: Store, workflow_id: str, log: Callable = print):
        self.store, self.id, self.seq, self.log = store, workflow_id, 0, log

    def step(self, name: str, fn: Callable[[str], object]):
        """Run fn once, ever. fn receives an idempotency key that is the same on every attempt."""
        self.seq += 1
        saved = self.store.get(self.id, self.seq)
        if saved is not None:
            self.log(f"  step {self.seq:>2} {name:<28} replayed from the database")
            return saved
        output = fn(f"{self.id}:{self.seq}")
        self.store.put(self.id, self.seq, name, output)
        self.log(f"  step {self.seq:>2} {name:<28} executed and recorded")
        return output


def run_durable_agent(model, tools: dict[str, Tool], request: str, wf: Workflow, execute: Callable,
                      crash_after_effect_of: str | None = None, max_turns: int = 30) -> str:
    """The same loop as loop.py, with every model call and every tool call wrapped in a step."""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": request}]
    for _ in range(max_turns):
        reply = wf.step("model", lambda key: model.complete(messages, for_model(tools)))
        messages.append(reply)
        calls = reply.get("tool_calls") or []
        if not calls:
            wf.store.emit(wf.id, wf.seq, "answer", reply["content"])
            return reply["content"]
        for c in calls:
            name, args = c["function"]["name"], json.loads(c["function"]["arguments"])

            def run_tool(key, name=name, args=args):
                out = execute(name, args, key)
                if name == crash_after_effect_of:
                    raise SimulatedCrash(f"server died after {name} took effect, before the step was recorded")
                return out

            output = wf.step(f"tool {name}", run_tool)
            wf.store.emit(wf.id, wf.seq, "tool", f"{name} -> {output[:70]}")
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": output})
    raise RuntimeError("agent exceeded max_turns")
