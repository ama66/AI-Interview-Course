"""Module 1b. Add ONE tool and a loop. The model asks; our code acts; the result goes back in."""
from _common import *
from payguard.loop import run_agent

ledger = Ledger()
tools = {"lookup_payment": build_tools(ledger)["lookup_payment"]}
print(run_agent(get_model(), tools, "What is the status of payment pay_1042?"))
