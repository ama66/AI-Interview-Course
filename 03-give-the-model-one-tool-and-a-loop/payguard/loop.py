"""The agent loop: call the model, run what it asks for, append the result, repeat."""
import json
from typing import Callable

from .tools import Tool, execute_tool, for_model

SYSTEM = "You are a payments support agent. Use the tools to look things up and act. Follow the support policy."


def run_agent(model, tools: dict[str, Tool], request: str, *, system: str = SYSTEM, execute: Callable | None = None,
              context=None, max_turns: int = 30, log: Callable = print) -> str:
    """Call -> append -> act -> observe -> repeat, until the model answers in plain text."""
    execute = execute or (lambda name, args: execute_tool(tools, name, args))
    messages = [{"role": "system", "content": system}, {"role": "user", "content": request}]
    for turn in range(1, max_turns + 1):
        if context:
            messages = context.fit(messages, log)                 # module 4: keep the context inside a budget
        reply = model.complete(messages, for_model(tools))        # 1. the model decides
        messages.append(reply)
        calls = reply.get("tool_calls") or []
        if not calls:
            log(f"TURN {turn}: final answer")
            return reply["content"]
        for c in calls:
            name, args = c["function"]["name"], json.loads(c["function"]["arguments"])
            log(f"TURN {turn}: model asks  {name}({json.dumps(args)})")
            output = execute(name, args)                          # 2. the HARNESS acts, not the model
            log(f"        harness says {output[:110]}")
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": output})   # 3. observe
    raise RuntimeError(f"agent exceeded max_turns={max_turns}")
