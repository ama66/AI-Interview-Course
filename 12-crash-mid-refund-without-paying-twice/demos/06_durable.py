"""Module 5. The server dies right after a refund is sent. What happens on restart?"""
import pathlib, tempfile
from _common import *
from payguard.durable import SimulatedCrash, Store, Workflow, run_durable_agent
from payguard.loop import run_agent
from payguard.tools import execute_tool

REQUEST = "Please refund half of payment pay_1053: one of the two coffees was wrong."
tmp = pathlib.Path(tempfile.mkdtemp())
model = get_model()

banner("LEFT: no durability. The server dies after the refund; the request is simply run again")
ledger = Ledger(tmp / "left.db")
tools = build_tools(ledger)
try:
    def dying(name, args):
        out = execute_tool(tools, name, args)
        if name == "issue_refund":
            raise SimulatedCrash("server died after issue_refund took effect")
        return out
    run_agent(model, tools, REQUEST, execute=dying, log=lambda *_: None)
except SimulatedCrash as e:
    print("CRASH:", e)
print("restart: run the request again from the beginning")
run_agent(model, tools, REQUEST, log=lambda *_: None)
left = ledger.refunds("pay_1053")
print(f"refunds on pay_1053: {len(left)}  ->  {money(sum(r['amount'] for r in left))} refunded for a request of {money(360)}")

banner("RIGHT: durable steps + an idempotency key per step")
ledger = Ledger(tmp / "right.db")
tools = build_tools(ledger)
store = Store(tmp / "workflows.db")
execute = lambda name, args, key: execute_tool(tools, name, args, **({"_idem_key": key} if tools[name].writes else {}))
try:
    run_durable_agent(model, tools, REQUEST, Workflow(store, "case-881"), execute, crash_after_effect_of="issue_refund")
except SimulatedCrash as e:
    print("CRASH:", e)
print("restart: the SAME workflow id runs again from the top")
answer = run_durable_agent(model, tools, REQUEST, Workflow(store, "case-881"), execute)
right = ledger.refunds("pay_1053")
print("ANSWER:", answer)
print(f"refunds on pay_1053: {len(right)}  ->  {money(sum(r['amount'] for r in right))} refunded")

banner("a client reconnects: the server replays the stored events")
for seq, kind, data in store.events("case-881"):
    print(f"  event step={seq} {kind}: {data}")
