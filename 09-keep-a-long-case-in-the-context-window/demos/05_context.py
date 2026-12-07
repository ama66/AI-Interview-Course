"""Module 4. A long case: review every payment. Watch the context grow, then get compacted."""
import pathlib, tempfile
from _common import *
from payguard.context import CaseMemory, ContextEngine
from payguard.loop import SYSTEM, run_agent

REQUEST = "Customer cus_7 says they were charged twice. Review all of their payments and refund any duplicate."
model = get_model()

banner("without a context engine: the message list only grows")
ledger = Ledger()
print(run_agent(model, build_tools(ledger), REQUEST, context=ContextEngine(model.summarize, compact_at=10**9)))

banner("with a budget of ~1200 tokens: compaction")
ledger = Ledger()
engine = ContextEngine(model.summarize, compact_at=1200, keep_recent=4)
print(run_agent(model, build_tools(ledger), REQUEST, context=engine))
print(f"compactions: {engine.compactions}   refunds in the ledger: {[(r['payment_id'], money(r['amount'])) for r in ledger.refunds()]}")

banner("case memory: facts that outlive the conversation")
memory = CaseMemory(pathlib.Path(tempfile.mkdtemp()) / "case_cus_7.md")
print(memory.remember("customer prefers refunds to the original card"))
print(memory.remember("duplicate charge pay_1043 refunded on 2026-12-02"))
print(memory.remember("customer prefers refunds to the original card"))
print(memory.hydrate(SYSTEM))
