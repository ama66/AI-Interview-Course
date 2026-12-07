"""LAB 12 - Regulated environments: evidence as a by-product. A tamper-evident ledger, an evidence pack, a storage scan."""
import json, re
from common import *

ledger = AuditLedger()
for p_id, who in (("P-1003", "ops.analyst.2"), ("P-1005", "ops.analyst.4")):
    p = by_id(p_id)
    ledger.add("intake", "exception.received", msg_id=p.msg_id, reason=p.reason, tenant=p.tenant)
    ledger.add("agent", "repair.proposed", msg_id=p.msg_id, repair=p.truth, model="payments-slm@2026-11-20", prompt_version="repair-v7")
    ledger.add("human", "repair.approved", msg_id=p.msg_id, by=who, shown={"amount": p.amount, "repair": p.truth})
    ledger.add("tool", "payment.resubmitted", msg_id=p.msg_id, key=f"{p.msg_id}:repair:1", amount=p.amount)

banner("the ledger verifies itself")
print(ledger.verify())

banner("someone edits history")
ledger.entries[2]["data"]["by"] = "ops.manager.1"              # make it look as if a manager approved
print(ledger.verify())
ledger.entries[2]["data"]["by"] = "ops.analyst.2"

banner("evidence pack for one payment: what an auditor asks for")
pack = [e for e in ledger.entries if e["data"].get("msg_id") == "P-1003"]
answers = {
    "who or what proposed the repair": next(e for e in pack if e["action"] == "repair.proposed")["data"],
    "who approved, and what were they shown": next(e for e in pack if e["action"] == "repair.approved")["data"],
    "what was executed": next(e for e in pack if e["action"] == "payment.resubmitted")["data"],
}
for q, a in answers.items():
    print(f"  {q}: {json.dumps(a)}")
print("  integrity:", ledger.verify()[1])

banner("storage scan: what must never be at rest in logs")
luhn = lambda n: sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(int(c) for c in reversed(n))) % 10 == 0
logs = ["agent trace: customer asked about card 4111111111111111 exp 12/27 cvv 123",
        "agent trace: repair proposed for P-1003, token <PAN_1>",
        "tool result: order 1234567890123456 shipped"]
for line in logs:
    pans = [m for m in re.findall(r"\b\d{13,19}\b", line) if luhn(m)]
    cvv = bool(re.search(r"\bcvv\s*\d{3,4}\b", line, re.I))
    print(f"  {'FAIL' if pans or cvv else 'ok  '}  {line[:62]:<62} {'card number in clear ' if pans else ''}{'security code stored' if cvv else ''}")
print("  a card's security code may not be stored after authorisation, and a full card number must be unreadable where stored")
