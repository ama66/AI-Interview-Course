"""Routing and handoffs. Every agent shares one runtime (the loop, the tools layer, the safety layer).
So an agent is only three things: a name, a system prompt, and the set of tools it may use."""
import json
from dataclasses import dataclass
from typing import Callable

from .tools import Tool, execute_tool, for_model, schema


@dataclass
class Agent:
    name: str
    system: str
    tools: tuple[str, ...]


AGENTS = {
    "triage": Agent("triage", "You are the triage agent. Understand the request, then hand off to the right specialist. You cannot move money.",
                    ("lookup_payment", "search_policy", "handoff")),
    "refunds": Agent("refunds", "You are the refunds specialist. Check the payment and the policy, then refund if allowed.",
                     ("lookup_payment", "search_policy", "issue_refund")),
    "disputes": Agent("disputes", "You are the disputes specialist. Open a dispute for charges the customer does not recognise.",
                      ("lookup_payment", "open_dispute")),
}

HANDOFF = Tool("handoff", "Hand this case to a specialist agent: 'refunds' or 'disputes'. Include a one-line summary.",
               schema({"to": "string", "summary": "string"}), lambda to, summary: f"handed off to {to}")


def run_routed(model, all_tools: dict[str, Tool], request: str, execute: Callable | None = None, log: Callable = print, max_turns: int = 20) -> str:
    catalog = dict(all_tools, handoff=HANDOFF)
    agent = AGENTS["triage"]
    messages = [{"role": "system", "content": agent.system}, {"role": "user", "content": request}]
    for _ in range(max_turns):
        mine = {n: catalog[n] for n in agent.tools}                 # the model only ever SEES this agent's tools
        reply = model.complete(messages, for_model(mine))
        messages.append(reply)
        calls = reply.get("tool_calls") or []
        if not calls:
            log(f"[{agent.name}] final answer")
            return reply["content"]
        for c in calls:
            name, args = c["function"]["name"], json.loads(c["function"]["arguments"])
            if name not in mine:                                     # and the harness enforces it, whatever the model asks
                output = f"DENIED: agent '{agent.name}' has no tool '{name}'"
            elif name == "handoff" and args.get("to") in AGENTS and args["to"] != "triage":
                log(f"[{agent.name}] handoff -> {args['to']}: {args['summary']}")
                agent = AGENTS[args["to"]]
                messages = [{"role": "system", "content": agent.system},
                            {"role": "user", "content": request},
                            {"role": "user", "content": f"[Summary of earlier work]\nHanded off from triage: {args['summary']}"}]
                break
            else:
                output = execute(name, args) if execute and name != "handoff" else execute_tool(mine, name, args)
            log(f"[{agent.name}] {name}({json.dumps(args)}) -> {output[:90]}")
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": output})
    raise RuntimeError("routing exceeded max_turns")
