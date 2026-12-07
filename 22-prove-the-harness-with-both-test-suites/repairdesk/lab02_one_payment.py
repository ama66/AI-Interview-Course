"""LAB 2 - The platform on one page: follow ONE rejected payment through every layer."""
from common import *

ledger = AuditLedger()
p = by_id("P-1005")
model = MockModel("payments-slm", quality=1.0, cost_per_1k=0.0002, latency_ms=80)
print(f"exception: {p.msg_id} {money(p.amount, p.ccy)} to {p.creditor}, rejected {p.reason} ({REASONS[p.reason].split(':')[0]})\n")

print("1 INTAKE      rules first:", rule_based(p) or "no certain rule -> investigate")
ledger.add("intake", "exception.received", msg_id=p.msg_id, reason=p.reason)

print("2 GATEWAY     data class: customer-confidential -> in-region model only; route =", model.name)
ledger.add("gateway", "model.routed", model=model.name, data_class="confidential")

out = model.classify(p)
print(f"3 RUNTIME     model proposes: {out['repair']} (confidence {out['confidence']})")
ledger.add("agent", "repair.proposed", repair=out["repair"], confidence=out["confidence"])

address = MASTER.get(p.creditor)
print(f"4 TOOLS       lookup_master_record({p.creditor!r}) -> {address}")
ledger.add("tool", "master.lookup", creditor=p.creditor, found=bool(address))

tier = REPAIRS[out["repair"]]
print(f"5 AUTONOMY    {out['repair']} is tier {tier}: " + {1: "automatic", 2: "needs a second person (four-eyes)", 3: "human only"}[tier])
approved_by = "ops.analyst.2"
ledger.add("human", "repair.approved", by=approved_by, repair=out["repair"])

key = f"{p.msg_id}:repair:1"
print(f"6 EXECUTE     resubmit with creditor address, idempotency key {key}")
ledger.add("tool", "payment.resubmitted", key=key, amount=p.amount, ccy=p.ccy)

print("7 EVIDENCE    ", ledger.verify()[1])
print("\nthe audit trail, produced as a by-product:")
for e in ledger.entries:
    print(f"  {e['n']} {e['actor']:<7} {e['action']:<20} {e['data']}")
