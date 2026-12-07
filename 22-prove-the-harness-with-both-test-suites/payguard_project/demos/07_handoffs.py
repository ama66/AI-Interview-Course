"""Module 6. Three agents, one runtime. Triage cannot move money; it hands off."""
from _common import *
from payguard.agents import AGENTS, run_routed
from payguard.safety import CaseScope, PermissionGate, SafeExecutor

for a in AGENTS.values():
    print(f"agent {a.name:<9} tools: {', '.join(a.tools)}")
for title, request in [("a refund request", "Please refund payment pay_1051, the coffee was never served."),
                       ("an unrecognised charge", "I do not recognise payment pay_1052. It is not mine.")]:
    banner(title)
    ledger = Ledger()
    tools = build_tools(ledger)
    safe = SafeExecutor(tools, CaseScope(ledger, "cus_7"), PermissionGate("normal"), lambda *a: True, log=lambda *_: None)
    print("ANSWER:", run_routed(get_model(), tools, request, execute=safe))
    print("ledger:", "refunds", [(r["payment_id"], money(r["amount"])) for r in ledger.refunds()], "| pay_1052 status:", ledger.payment("pay_1052")["status"])
