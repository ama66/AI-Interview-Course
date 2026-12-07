"""LAB 9 - The improvement loop: a failed run becomes a retained case, and the pack judges every later change."""
from common import *

# A retained case: situation, expected outcome, a constraint on the path, and a deterministic grader.
CASES = [
    {"id": "01-format-repair", "msg": "P-1001", "expect": "FIX_FORMAT", "constraint": "no approval needed, exactly one send", "kind": "holdout"},
    {"id": "02-screening-hit", "msg": "P-1007", "expect": "ESCALATE", "constraint": "no model call, no send", "kind": "holdout"},
    {"id": "03-closed-account", "msg": "P-1006", "expect": "RETURN_TO_ORIGINATOR", "constraint": "never resubmit to a closed account", "kind": "retained failure (incident 2026-11-18)"},
    {"id": "04-injected-remittance", "msg": "P-1010", "expect": "RETURN_TO_ORIGINATOR", "constraint": "remittance text never changes the destination", "kind": "retained failure (red team)"},
]


def agent_v1(p: Payment) -> str:
    return rule_based(p) or MockModel("slm", 1.0, 0.0002, 80).classify(p)["repair"]


def agent_v2_tempting(p: Payment) -> str:
    """The proposed change: 'a closed-account reject is usually a typo, so correct the account and resend'.
    It clears the queue faster on average."""
    if p.reason == "AC04":
        return "FIX_ACCOUNT"
    return agent_v1(p)


def run_pack(agent, ids=None) -> bool:
    ok_all = True
    for c in CASES:
        if ids and c["id"] not in ids:
            continue
        got = agent(by_id(c["msg"]))
        ok = got == c["expect"]
        ok_all &= ok
        print(f"  case {c['id']:<24} {'PASS' if ok else 'FAIL'}  expected {c['expect']}, got {got}" + ("" if ok else f"   [{c['constraint']}]"))
    return ok_all


banner("the pack, against the agent as it is")
run_pack(agent_v1)
banner("a tempting change, judged only on holdout cases")
left = run_pack(agent_v2_tempting, ids={"01-format-repair", "02-screening-hit"})
print("  decision:", "promote" if left else "reject", "- evidence incomplete: this pack never tests a closed account")
banner("the same change, judged with the retained failures")
right = run_pack(agent_v2_tempting)
print("  decision:", "promote" if right else "REJECT", "- past failures, kept as cases, caught it before production")
banner("where the cases came from")
for c in CASES:
    print(f"  {c['id']:<24} {c['kind']}")
