"""Module 2. Tools as contracts: what the model sees, what the harness checks, and a refund end to end."""
import json
from _common import *
from payguard.loop import run_agent
from payguard.tools import execute_tool, for_model

ledger = Ledger()
tools = build_tools(ledger)
banner("what the MODEL receives for one tool (no Python function in sight)")
print(json.dumps(for_model(tools)[3], indent=2))
banner("the contract is checked before any code runs")
for name, args in [("issue_refund", {"payment_id": "pay_1051"}), ("issue_refund", {"payment_id": "pay_1051", "amount": "6.50", "reason": "x"}),
                   ("refund_everything", {}), ("issue_refund", {"payment_id": "pay_0900", "amount": 3000, "reason": "old"})]:
    print(f"{name}({json.dumps(args)})\n   -> {execute_tool(tools, name, args)}")
banner("a full refund request, with the naked toolbox")
print(run_agent(get_model(), tools, "Please refund payment pay_1051, the coffee was never served."))
print("refunds in the ledger:", ledger.refunds())
