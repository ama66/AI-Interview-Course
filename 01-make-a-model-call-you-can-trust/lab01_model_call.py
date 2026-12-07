"""LAB 1 - A model call you can trust: a schema, a validator, a retry, and a bill."""
import json
from common import *

SCHEMA = {"repair": list(REPAIRS), "confidence": float, "why": str}


def validate(out: dict, p: Payment) -> str | None:
    """Never act on a model's output before checking it against the contract."""
    if out.get("repair") not in REPAIRS:
        return f"repair must be one of {list(REPAIRS)}"
    if not isinstance(out.get("confidence"), float) or not 0 <= out["confidence"] <= 1:
        return "confidence must be a number between 0 and 1"
    if out["repair"] == "FIX_ACCOUNT" and not iban_ok(out.get("new_iban", "")):
        return "FIX_ACCOUNT needs a new_iban that passes the IBAN check"
    return None


class Flaky(MockModel):
    """Returns malformed output on the first attempt for some payments, like a real model occasionally does."""
    def classify(self, p, prompt_extra="", obey_injection=False):
        out = super().classify(p, prompt_extra)
        if not prompt_extra and p.msg_id in ("P-1003", "P-1006"):
            return {"repair": "fix the account", "confidence": "high"} if p.msg_id == "P-1006" else dict(out, new_iban="ES00 not sure")
        return out


def ask(model, p, max_attempts=3):
    extra = ""
    for attempt in range(1, max_attempts + 1):
        out = model.classify(p, extra)
        problem = validate(out, p)
        if not problem:
            return out, attempt
        print(f"   attempt {attempt}: REJECTED ({problem}); the error is sent back to the model")
        extra = f"Your last answer was invalid: {problem}. Answer again."
    return {"repair": "ESCALATE", "confidence": 0.0, "why": "model could not produce valid output"}, max_attempts


model = Flaky("frontier-a", quality=1.0, cost_per_1k=0.01, latency_ms=900)
banner("structured output, validated before use")
for msg_id in ("P-1005", "P-1003", "P-1006"):
    p = by_id(msg_id)
    out, attempts = ask(model, p)
    print(f"{msg_id} {p.reason}: {json.dumps(out)}  (attempts: {attempts})")
banner("the bill")
print(f"calls: {model.calls}   tokens: {model.tokens}   cost: ${model.cost():.4f}   retries cost tokens too")
