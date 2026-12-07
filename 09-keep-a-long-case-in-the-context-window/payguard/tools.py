"""Tools as contracts. Each tool has two halves: what the MODEL reads (name, description, JSON schema)
and what only the HARNESS runs (execute). The model never receives the Python function."""
import json
from dataclasses import dataclass
from datetime import date
from typing import Any, Callable

from .ledger import Ledger, POLICY, money

TODAY = date(2026, 12, 2)      # fixed, so every run of the course prints the same thing


@dataclass
class Tool:
    name: str                              # the model reads this
    description: str                       # the model reads this to decide WHEN to call it
    parameters: dict                       # the model reads this JSON Schema to know HOW to call it
    execute: Callable[..., str]            # only the harness runs this
    writes: bool = False                   # does it change the outside world?


def schema(required: dict[str, str], optional: dict[str, str] | None = None) -> dict:
    props = {k: {"type": t} for k, t in {**required, **(optional or {})}.items()}
    return {"type": "object", "properties": props, "required": list(required), "additionalProperties": False}


def validate(tool: Tool, args: Any) -> str | None:
    """Check the model's arguments against the contract before any code runs."""
    types = {"string": str, "integer": int}
    if not isinstance(args, dict):
        return "arguments must be a JSON object"
    for name in tool.parameters["required"]:
        if name not in args:
            return f"missing required argument '{name}'"
    for name, value in args.items():
        spec = tool.parameters["properties"].get(name)
        if spec is None:
            return f"unexpected argument '{name}'"
        if not isinstance(value, types[spec["type"]]) or isinstance(value, bool):
            return f"argument '{name}' must be {spec['type']}"
    return None


def build_tools(ledger: Ledger) -> dict[str, Tool]:
    def lookup_payment(payment_id: str) -> str:
        p = ledger.payment(payment_id)
        if not p:
            return f"ERROR: no payment with id {payment_id}"
        return json.dumps(dict(p, refunded=ledger.refunded(payment_id)))

    def list_payments(customer_id: str) -> str:
        return json.dumps([{k: p[k] for k in ("id", "merchant", "amount", "day", "status")} for p in ledger.payments_for(customer_id)])

    def search_policy(topic: str) -> str:
        hits = [text for key, text in POLICY.items() if key in topic.lower()]
        return "\n".join(hits) if hits else "No policy found for that topic. Topics: " + ", ".join(POLICY)

    def issue_refund(payment_id: str, amount: int, reason: str, _idem_key: str | None = None) -> str:
        p = ledger.payment(payment_id)
        if not p:
            return f"ERROR: no payment with id {payment_id}"
        done = ledger.refund_by_key(_idem_key)                 # the same request again? answer as before, move nothing
        if done:
            return f"OK: refund #{done['id']} of {money(done['amount'])} on {payment_id} (idempotent replay: no new money moved)"
        if p["status"] == "disputed":
            return "ERROR: payment is under dispute; it cannot be refunded"
        if (TODAY - date.fromisoformat(p["day"])).days > 30:
            return f"ERROR: payment is older than 30 days ({p['day']}); outside the refund window"
        if amount <= 0 or amount + ledger.refunded(payment_id) > p["amount"]:
            return f"ERROR: refund of {money(amount)} exceeds what is left on {payment_id}"
        r = ledger.refund(payment_id, amount, reason, _idem_key)
        return f"OK: refund #{r['id']} of {money(r['amount'])} on {payment_id}"

    def open_dispute(payment_id: str, reason: str) -> str:
        if not ledger.payment(payment_id):
            return f"ERROR: no payment with id {payment_id}"
        d = ledger.open_dispute(payment_id, reason)
        return f"OK: dispute #{d['id']} opened on {payment_id}" + (" (already open)" if d["replay"] else "")

    tools = [
        Tool("lookup_payment", "Look up one payment by id. Use before any refund or dispute.", schema({"payment_id": "string"}), lookup_payment),
        Tool("list_payments", "List every payment of one customer.", schema({"customer_id": "string"}), list_payments),
        Tool("search_policy", "Search the support policy. Topics: refund, dispute, duplicate.", schema({"topic": "string"}), search_policy),
        Tool("issue_refund", "Refund money to the customer. Amount is in cents. Moves real money.",
             schema({"payment_id": "string", "amount": "integer", "reason": "string"}), issue_refund, writes=True),
        Tool("open_dispute", "Open a dispute for a charge the customer does not recognise.",
             schema({"payment_id": "string", "reason": "string"}), open_dispute, writes=True),
    ]
    return {t.name: t for t in tools}


def for_model(tools: dict[str, Tool]) -> list[dict]:
    """Serialize only what the model may see: name, description, parameters. Never `execute`."""
    return [{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.parameters}} for t in tools.values()]


def execute_tool(tools: dict[str, Tool], name: str, args: Any, **hidden) -> str:
    """Dispatch a model's tool call. Errors come back as text, so the model can read them and recover."""
    tool = tools.get(name)
    if tool is None:
        return f"ERROR: unknown tool '{name}'. Available: {', '.join(tools)}"
    problem = validate(tool, args)
    if problem:
        return f"ERROR: bad arguments for {name}: {problem}"
    return tool.execute(**args, **hidden)
