"""Module 1a. A model with no tools can only produce text. The payment exists; the model cannot see it."""
from _common import *

ledger = Ledger()
print("the ledger has:", ledger.payment("pay_1042"))
reply = get_model().complete([{"role": "user", "content": "What is the status of payment pay_1042?"}])
print("the model says:", reply["content"])
