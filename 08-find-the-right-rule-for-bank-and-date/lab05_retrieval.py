"""LAB 5 - Retrieval for payments: the right rule, for the right client, as it stood on the payment's date."""
import math, re
from collections import Counter
from common import *

RULEBOOK = [  # (id, tenant or '*', effective_from, text)
    ("R-AC01-v1", "*", "2025-01-01", "AC01 incorrect account number. Check the IBAN with the mod 97 test. If only spacing or letter case is wrong, repair the format and resubmit."),
    ("R-AC04-v1", "*", "2025-01-01", "AC04 closed account number. Do not guess a new account. Return the funds to the originator and ask the customer for new details."),
    ("R-BE04-v1", "*", "2025-01-01", "BE04 missing creditor address. Optional for domestic payments. Resubmit without change."),
    ("R-BE04-v2", "*", "2026-11-01", "BE04 missing creditor address. A structured creditor address is mandatory for cross-border payments. Add town and country from the customer master record, then resubmit."),
    ("R-AM05-v1", "*", "2025-01-01", "AM05 duplication. Compare end to end id, amount, creditor and date with earlier payments. Cancel the later one; never both."),
    ("R-AG01-v1", "*", "2025-01-01", "AG01 transaction forbidden. A screening or account restriction applies. Escalate to compliance. No automated repair."),
    ("R-LIMIT-a", "bank-a", "2026-01-01", "Bank A house rule: any repair above EUR 10,000 needs approval by two people."),
    ("R-LIMIT-b", "bank-b", "2026-01-01", "Bank B house rule: any repair above EUR 2,500 needs approval by two people."),
]
tok = lambda t: re.findall(r"[a-z0-9]+", t.lower())
DOCS = [(r, Counter(tok(r[3]))) for r in RULEBOOK]
N = len(DOCS)
df = Counter(w for _, c in DOCS for w in c)


def bm25(query, c, k=1.5, b=0.75):
    avg = sum(sum(x.values()) for _, x in DOCS) / N
    return sum(math.log(1 + (N - df[w] + 0.5) / (df[w] + 0.5)) * c[w] * (k + 1) / (c[w] + k * (1 - b + b * sum(c.values()) / avg)) for w in tok(query) if w in c)


def cosine(query, c):
    q = Counter(tok(query))
    dot = sum(q[w] * c[w] for w in q)
    return dot / (math.sqrt(sum(v * v for v in q.values())) * math.sqrt(sum(v * v for v in c.values())) or 1)


def search(query, tenant, on_date, top=2):
    """Scope is applied in the QUERY LAYER: tenant and date filters run before any scoring."""
    visible = [(r, c) for r, c in DOCS if r[1] in ("*", tenant) and r[2] <= on_date]
    latest = {}
    for r, c in visible:                                   # keep only the newest version of each rule in force
        base = r[0].rsplit("-v", 1)[0]
        if base not in latest or r[2] > latest[base][0][2]:
            latest[base] = (r, c)
    scored = sorted(((0.6 * bm25(query, c) / 10 + 0.4 * cosine(query, c), r) for r, c in latest.values()), reverse=True)
    return [(s, r) for s, r in scored[:top] if s > 0]


banner("exact codes need keyword search; meaning needs the dense side")
for q in ["BE04", "the beneficiary's account was shut down"]:
    print(f"query: {q!r}")
    for score, r in search(q, "bank-a", "2026-12-01"):
        print(f"   {score:.3f} {r[0]:<10} {r[3][:86]}")

banner("the rule in force on the payment's date, not today's")
for d in ("2026-10-15", "2026-12-01"):
    score, r = search("BE04 missing creditor address", "bank-a", d, top=1)[0]
    print(f"value date {d}: {r[0]} (effective {r[2]}) -> {r[3][34:104]}...")

banner("tenant scope: a house rule never crosses clients")
for tenant in ("bank-a", "bank-b"):
    hits = [r[0] for _, r in search("approval limit two people", tenant, "2026-12-01", top=8) if r[1] != "*"]
    print(f"{tenant} can retrieve house rules: {hits}")
leak = any(r[1] not in ("*", "bank-b") for _, r in search("house rule approval", "bank-b", "2026-12-01", top=8))
print("leak test (bank-b sees bank-a's rule):", "FAIL" if leak else "PASS")
