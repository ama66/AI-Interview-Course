"""LAB 10 - Attack the check: a reconciliation that passes over a real fault, and the stronger one that catches it."""
from common import *

instructed = [(p.msg_id, p.amount, p.ccy) for p in EXCEPTIONS[:6]]            # what the bank told the rail to pay
settled_ok = list(instructed)
# A seeded fault: two errors that cancel out. P-1001 settles 100.00 too high, P-1003 settles 100.00 too low.
settled_bad = [(m, a + 10000 if m == "P-1001" else a - 10000 if m == "P-1003" else a, c) for m, a, c in instructed]
# A second fault: a USD payment settled as EUR for the same number.
settled_ccy = [(m, a, "EUR" if m == "P-1005" else c) for m, a, c in instructed]


def check_v1(instructed, settled) -> bool:
    """The check most teams start with: the totals agree."""
    return sum(a for _, a, _ in instructed) == sum(a for _, a, _ in settled)


def check_v2(instructed, settled) -> list[str]:
    """Stronger: every payment matches one to one, on amount AND currency, with nothing extra and nothing missing."""
    want, got, problems = {m: (a, c) for m, a, c in instructed}, {m: (a, c) for m, a, c in settled}, []
    for m in want:
        if m not in got:
            problems.append(f"{m} missing from settlement")
        elif got[m] != want[m]:
            problems.append(f"{m} instructed {money(*want[m][::1])} settled {money(*got[m])}")
    problems += [f"{m} settled but never instructed" for m in got if m not in want]
    if len(settled) != len(got):
        problems.append("a payment id appears twice in settlement")
    return problems


banner("three states, as in the Hardcore course")
print("state 1: check-v1 over offsetting errors   ->", "GREEN (the fault is invisible)" if check_v1(instructed, settled_bad) else "RED")
print("         check-v1 over a currency mix-up   ->", "GREEN (the fault is invisible)" if check_v1(instructed, settled_ccy) else "RED")
for label, data in (("offsetting errors", settled_bad), ("a currency mix-up", settled_ccy)):
    found = check_v2(instructed, data)
    print(f"state 2: check-v2 over {label:<18} -> {'RED' if found else 'GREEN'}")
    for f in found:
        print("            ", f)
print("state 3: check-v2 over correct settlement  ->", "GREEN (no false alarm)" if not check_v2(instructed, settled_ok) else "RED (false alarm)")

banner("ask of every check: which wrong result would still pass?")
dup = settled_ok + [settled_ok[0]]
print("a duplicated settlement line: check-v1", "GREEN" if check_v1(instructed, dup) else "RED", "| check-v2", "RED" if check_v2(instructed, dup) else "GREEN")
print("check-v2 still cannot see: a payment settled correctly to the WRONG beneficiary. That needs the account in the match key.")
