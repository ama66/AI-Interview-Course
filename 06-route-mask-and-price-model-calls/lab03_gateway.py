"""LAB 3 - The model gateway for payments: data classes, tokenization, a cascade, and unit economics."""
import re
from common import *

SLM = MockModel("payments-slm (in-region)", quality=0.80, cost_per_1k=0.0002, latency_ms=80)
FRONTIER = MockModel("frontier-a (external)", quality=0.97, cost_per_1k=0.0100, latency_ms=900)
ALLOW = {"public": [SLM, FRONTIER], "confidential": [SLM, FRONTIER], "cardholder": [SLM]}   # cardholder data never leaves
FLOOR = 0.80
PAN = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")


def luhn_ok(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()][::-1]
    return sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(digits)) % 10 == 0


def tokenize(text: str, vault: dict) -> str:
    """Replace account identifiers with tokens BEFORE any external call. The vault stays inside."""
    def swap(kind, value):
        token = f"<{kind}_{len(vault) + 1}>"
        vault[token] = value
        return token
    text = PAN.sub(lambda m: swap("PAN", m.group()) if luhn_ok(m.group()) else m.group(), text)
    return re.sub(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b", lambda m: swap("IBAN", m.group()) if iban_ok(m.group()) else m.group(), text)


def route(p: Payment, data_class: str):
    """Cheapest allowed model first; escalate only when it is unsure."""
    for model in ALLOW[data_class]:
        out = model.classify(p)
        if out["confidence"] >= FLOOR or model is ALLOW[data_class][-1]:
            return model, out


banner("tokenization before an external call")
vault = {}
text = "Refund card 4111 1111 1111 1111 for order 1234 5678 9012 3456, pay to DE89370400440532013000"
print("in :", text); print("out:", tokenize(text, vault)); print("vault (never leaves):", vault)
print("note: 1234 5678 9012 3456 fails the Luhn check, so it is an order number, not a card")

banner("cascade: small model first, escalate when unsure")
queue = [p for p in EXCEPTIONS if not rule_based(p)]
right = 0
for p in queue:
    model, out = route(p, "confidential")
    right += out["repair"] == p.truth
    print(f"{p.msg_id} -> {model.name:<26} {out['repair']:<21} conf {out['confidence']}  {'ok' if out['repair'] == p.truth else 'WRONG'}")

banner("unit economics")
total = SLM.cost() + FRONTIER.cost()
print(f"SLM calls {SLM.calls}, frontier calls {FRONTIER.calls}  (SLM answered alone on {len(queue) - FRONTIER.calls} of {len(queue)})")
print(f"model cost ${total:.4f}  ->  ${total / max(right, 1):.5f} per correctly classified exception ({right}/{len(queue)} correct)")
print("cardholder-data route allows:", [m.name for m in ALLOW["cardholder"]])
