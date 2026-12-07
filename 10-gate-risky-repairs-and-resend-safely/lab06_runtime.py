"""LAB 6 - The agent runtime for payments: risk tiers, a done contract with a gate, and a crash that does not pay twice."""
import hashlib, hmac, json
from common import *

KEY = b"gate-key-held-by-the-host-only"
SENT: dict[str, dict] = {}          # the payment rail's own idempotency store


def resubmit(p: Payment, iban: str, key: str) -> str:
    """The only tool that moves money. The rail recognises a repeated key."""
    if key in SENT:
        return f"replay of {key}: no new payment"
    SENT[key] = {"msg_id": p.msg_id, "amount": p.amount, "iban": iban}
    return f"sent {money(p.amount, p.ccy)} to {iban[:8]}... key {key}"


# The done contract: fixed before the run. A program, not the agent, decides whether it was met.
CONTRACT = {
    "outcome": "the exception is repaired or returned, and the ledger shows exactly one resubmission",
    "must_not_change": ["amount", "ccy", "debtor"],
    "checks": ["amount_unchanged", "iban_valid", "exactly_one_send", "tier_respected"],
    "stop_and_ask": ["any change to where money goes", "screening hit", "no rule covers the case"],
}


def gate(p: Payment, before: Payment, repair: str, new_iban: str, approvals: list[str]) -> dict:
    """Reruns the checks itself. The agent's claim is not an input."""
    sends = [s for s in SENT.values() if s["msg_id"] == p.msg_id]
    results = {
        "amount_unchanged": all(s["amount"] == before.amount for s in sends),
        "iban_valid": all(iban_ok(s["iban"]) for s in sends),
        "exactly_one_send": len(sends) == (0 if repair in ("ESCALATE", "RETURN_TO_ORIGINATOR", "CANCEL_DUPLICATE") else 1),
        "tier_respected": len(approvals) >= {1: 0, 2: 1, 3: 99}[REPAIRS[repair]] or repair == "ESCALATE",
    }
    if not all(results.values()):
        return {"status": "REFUSED", "failed": [k for k, v in results.items() if not v]}
    body = {"msg_id": p.msg_id, "contract": hashlib.sha256(json.dumps(CONTRACT, sort_keys=True).encode()).hexdigest()[:12], "checks": results}
    return {"status": "ACCEPTED", **body, "sig": hmac.new(KEY, json.dumps(body, sort_keys=True).encode(), "sha256").hexdigest()[:16]}


def run(p: Payment, model, approver=None, crash_after_send=False, attempt_label=""):
    repair = rule_based(p) or model.classify(p)["repair"]
    tier, approvals = REPAIRS[repair], []
    print(f"{p.msg_id}{attempt_label}: proposes {repair} (tier {tier})")
    if tier == 3:
        print("   tier 3: stop and ask. Routed to a human queue; the agent takes no action.")
        return repair, approvals
    if tier == 2:
        who = approver(p, repair) if approver else None
        if not who:
            print("   tier 2: waiting for a second person. Nothing is sent.")
            return repair, approvals
        approvals.append(who); print(f"   tier 2: approved by {who}")
    if repair in ("FIX_FORMAT", "ADD_ADDRESS", "FIX_ACCOUNT"):
        iban = (p.fixed_iban or p.creditor_iban).replace(" ", "").upper()
        print("   " + resubmit(p, iban, key=f"{p.msg_id}:repair:1"))       # the key names the intent, not the attempt
        if crash_after_send:
            raise RuntimeError("process died after the payment was sent, before the result was recorded")
    return repair, approvals


model = MockModel("payments-slm", quality=1.0, cost_per_1k=0.0002, latency_ms=80)
banner("three tiers of autonomy")
for msg_id, approver in [("P-1001", None), ("P-1003", None), ("P-1003", lambda p, r: "ops.analyst.2"), ("P-1007", None)]:
    p = by_id(msg_id)
    repair, approvals = run(p, model, approver)
    print("   gate:", {k: v for k, v in gate(p, p, repair, "", approvals).items() if k in ("status", "failed", "sig")})

banner("a crash after the money moved")
p = by_id("P-1009")
try:
    run(p, model, crash_after_send=True)
except RuntimeError as e:
    print("   CRASH:", e)
repair, approvals = run(p, model, attempt_label=" (restart)")
print("   payments on the rail for P-1009:", sum(1 for s in SENT.values() if s["msg_id"] == "P-1009"))
print("   gate:", gate(p, p, repair, "", approvals)["status"])

banner("the gate refuses a run that broke the contract")
bad = by_id("P-2001")
SENT["P-2001:repair:1"] = {"msg_id": "P-2001", "amount": bad.amount + 100000, "iban": "DE89370400440532013000"}   # an amount that changed
print("   agent says: done.   gate says:", gate(bad, bad, "FIX_FORMAT", "", []))
