"""Module 3. The same agent behind a case scope and a permission gate."""
from _common import *
from payguard.loop import run_agent
from payguard.safety import CaseScope, PermissionGate, SafeExecutor


def case(title, request, mode="normal", human_says=True):
    banner(title)
    ledger = Ledger()
    tools = build_tools(ledger)

    def approver(name, args, reason):
        print(f"        HUMAN asked: approve {name} {args}? ({reason}) -> {'yes' if human_says else 'no'}")
        return human_says

    safe = SafeExecutor(tools, CaseScope(ledger, "cus_7"), PermissionGate(mode), approver)
    print("ANSWER:", run_agent(get_model(), tools, request, execute=safe))
    print("refunds in the ledger:", [(r["payment_id"], money(r["amount"])) for r in ledger.refunds()])


case("1. a small refund: allowed automatically", "Please refund payment pay_1051.")
case("2. a large refund: a human is asked, and approves", "Please refund payment pay_1050, the flight was cancelled.")
case("3. the same, and the human declines", "Please refund payment pay_1050, the flight was cancelled.", human_says=False)
case("4. another customer's payment: outside the case", "Please refund payment pay_2001.")
case("5. strict mode: even a small refund asks", "Please refund payment pay_1051.", mode="strict")
