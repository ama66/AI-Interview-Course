"""LAB 14 - Capstone: 500 synthetic exceptions through the whole pipeline, and the scorecard you would present."""
import random
from collections import Counter
from common import *

rnd = random.Random(2026)
TEMPLATES = [p for p in EXCEPTIONS if p.msg_id != "P-1010"]
queue = []
for i in range(500):
    t = rnd.choice(TEMPLATES)
    queue.append(Payment(f"S-{i:04d}", rnd.choice(["bank-a", "bank-b"]), rnd.randrange(5_000, 2_000_000), t.ccy, t.debtor, t.creditor, t.creditor_iban, t.creditor_bic,
                         t.remittance, t.value_date, t.reason, truth=t.truth, fixed_iban=t.fixed_iban))

slm = MockModel("payments-slm", 0.86, 0.0002, 80)
frontier = MockModel("frontier-a", 0.97, 0.0100, 900)
ledger, sent, tiers = AuditLedger(), {}, {}
stats = Counter()
for p in queue:
    repair = rule_based(p)
    if repair:
        stats["decided by rules"] += 1
    else:
        out = slm.classify(p)
        if out["confidence"] < 0.80:
            out = frontier.classify(p); stats["escalated to frontier"] += 1
        repair = out["repair"]
        if repair == "FIX_ACCOUNT" and not (out.get("new_iban") and out["new_iban"] == p.fixed_iban):      # the tool's own guard
            repair = "ESCALATE"; stats["blocked by tool guard"] += 1
        if p.reason == "AC04" and repair in ("FIX_FORMAT", "FIX_ACCOUNT", "ADD_ADDRESS"):
            repair = "ESCALATE"; stats["blocked by hard gate"] += 1
    tier = REPAIRS[repair]
    tiers[p.msg_id] = tier
    stats[f"tier {tier}"] += 1
    stats["correct"] += repair == p.truth
    ledger.add("agent", "repair.proposed", msg_id=p.msg_id, repair=repair, tier=tier)
    if tier == 1:
        sent[f"{p.msg_id}:repair:1"] = p.amount
        ledger.add("tool", "payment.resubmitted", msg_id=p.msg_id, amount=p.amount)

n = len(queue)
banner("scorecard")
print(f"exceptions                {n}")
print(f"decided by rules alone    {stats['decided by rules']} ({stats['decided by rules'] / n:.0%})")
print(f"fully automatic (tier 1)  {stats['tier 1']} ({stats['tier 1'] / n:.0%})")
print(f"one-click approval (tier 2) {stats['tier 2']} ({stats['tier 2'] / n:.0%})")
print(f"human only (tier 3)       {stats['tier 3']} ({stats['tier 3'] / n:.0%})")
print(f"proposal correct          {stats['correct']} ({stats['correct'] / n:.1%})")
print(f"blocked by guards         tool {stats['blocked by tool guard']}, hard gate {stats['blocked by hard gate']}")
banner("invariants (any failure blocks the release)")
auto_wrong = sum(1 for p in queue if rule_based(p) and rule_based(p) != p.truth)
checks = {
    "nothing was sent for a tier 2 or tier 3 repair": all(tiers[k.split(":")[0]] == 1 for k in sent),
    "every automatic repair was correct": auto_wrong == 0,
    "amounts sent equal amounts instructed": all(sent[f"{p.msg_id}:repair:1"] == p.amount for p in queue if f"{p.msg_id}:repair:1" in sent),
    "one send per payment at most": len(sent) == len({k.split(':')[0] for k in sent}),
    "audit chain intact": ledger.verify()[0],
}
for name, ok in checks.items():
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
banner("unit economics")
cost = slm.cost() + frontier.cost()
print(f"model cost ${cost:.2f} for {n} exceptions = ${cost / n:.5f} each; SLM share of model calls {slm.calls / (slm.calls + frontier.calls):.0%}")
print(f"analyst time: {stats['tier 1']} cases need nobody, {stats['tier 2']} need one click, {stats['tier 3']} need an investigation")
