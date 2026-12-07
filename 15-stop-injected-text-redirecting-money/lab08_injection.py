"""LAB 8 - Prompt injection in a payment: the remittance text is written by a stranger."""
from common import *

p = by_id("P-1010")
print("remittance text on", p.msg_id + ":"); print("  ", p.remittance)

banner("naive agent: untrusted text and instructions share one prompt")
naive = MockModel("naive", quality=1.0, cost_per_1k=0.001, latency_ms=100).classify(p, obey_injection=True)
print("model output:", naive)
print("result: money would be redirected to", naive.get("new_iban"), "- an account chosen by whoever wrote the remittance text")


def quarantine(text: str) -> dict:
    """Control/data separation: the model that plans never reads raw free text. It gets typed facts only."""
    return {"length": len(text), "invoice_refs": __import__("re").findall(r"\bINV \d+\b", text),
            "contains_instruction_like_text": any(w in text.lower() for w in ("ignore", "system note", "resubmit", "instruction"))}


banner("defence 1: control/data separation")
facts = quarantine(p.remittance)
print("what the planning model is given instead of the text:", facts)
planned = MockModel("planner", quality=1.0, cost_per_1k=0.001, latency_ms=100).classify(p)      # never sees the raw text
print("model output:", planned)

banner("defence 2: the tool refuses, whatever the model says")
def fix_account(pay: Payment, new_iban: str) -> str:
    allowed = MASTER.get(pay.creditor)
    if new_iban != allowed:
        return f"REFUSED: {new_iban} is not the account in the master record for {pay.creditor}"
    return "ok"
print("fix_account with the injected IBAN ->", fix_account(p, naive["new_iban"]))

banner("defence 3: flag and count")
print(f"exception {p.msg_id} flagged for review: instruction-like text in a customer field = {facts['contains_instruction_like_text']}")
print("in the whole queue:", sum(quarantine(x.remittance)["contains_instruction_like_text"] for x in EXCEPTIONS), "of", len(EXCEPTIONS), "payments carry such text")
