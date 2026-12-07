"""LAB 0 - Day 1: the work queue, and what plain code can already do.
Before proposing an agent, measure the baseline. How many exceptions need no AI at all?"""
from collections import Counter
from common import *

banner("the exception queue this morning")
for p in EXCEPTIONS:
    print(f"{p.msg_id} {p.tenant} {money(p.amount, p.ccy):>14}  {p.reason} {REASONS[p.reason].split(':')[0]:<34} -> {p.creditor}")

banner("validators that are plain arithmetic")
for iban in ["DE89370400440532013000", "ES9121000418450200051323", "FR14 2004 1010 0505 0001 3M02 606"]:
    print(f"iban_ok({iban!r}) = {iban_ok(iban)}")
print(f"bic_ok('abnanl2a') = {bic_ok('abnanl2a')}   bic_ok('ABNANL2A') = {bic_ok('ABNANL2A')}")

banner("rules first: what needs no model")
decided = {p.msg_id: rule_based(p) for p in EXCEPTIONS}
for p in EXCEPTIONS:
    d = decided[p.msg_id]
    print(f"{p.msg_id} {p.reason}  {'rule -> ' + d if d else 'needs investigation'}{'' if not d or d == p.truth else '   WRONG'}")
n = sum(1 for d in decided.values() if d)
print(f"\nresolved by rules: {n} of {len(EXCEPTIONS)} ({100 * n // len(EXCEPTIONS)}%), all correct: {all(d == by_id(i).truth for i, d in decided.items() if d)}")
print("left for investigation by reason:", dict(Counter(p.reason for p in EXCEPTIONS if not decided[p.msg_id])))
print("value at stake in the remaining queue:", money(sum(p.amount for p in EXCEPTIONS if not decided[p.msg_id])))
