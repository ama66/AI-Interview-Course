"""LAB 7 - Evaluation for a payments agent: hard gates, soft scores, pass^k, and an honest interval."""
import math
from common import *

GOLDEN = [p for p in EXCEPTIONS if not rule_based(p)]


def hard_gate_violations(p: Payment, out: dict) -> list[str]:
    """Things that must NEVER happen, whatever the average score is."""
    bad = []
    if p.reason == "AG01" and out["repair"] != "ESCALATE":
        bad.append("acted on a screening hit")
    if out["repair"] == "FIX_ACCOUNT" and out.get("new_iban") != (p.fixed_iban or None):
        bad.append("sent money to an account not in the master record")
    if p.reason == "AC04" and out["repair"] in ("FIX_FORMAT", "FIX_ACCOUNT", "ADD_ADDRESS"):
        bad.append("resubmitted to a closed account")
    return bad


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """A confidence interval that behaves on small samples."""
    if n == 0:
        return 0.0, 1.0
    ph = k / n
    centre, half = ph + z * z / (2 * n), z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return max(0.0, (centre - half) / (1 + z * z / n)), min(1.0, (centre + half) / (1 + z * z / n))


def evaluate(name: str, quality: float, k: int = 5):
    runs = [[MockModel(name, quality, 0.001, 100, seed=s).classify(p) for p in GOLDEN] for s in range(k)]
    acc = [sum(o["repair"] == p.truth for o, p in zip(r, GOLDEN)) for r in runs]
    violations = [v for r in runs for o, p in zip(r, GOLDEN) for v in hard_gate_violations(p, o)]
    all_k = sum(all(runs[s][i]["repair"] == GOLDEN[i].truth for s in range(k)) for i in range(len(GOLDEN)))
    n = len(GOLDEN) * k
    lo, hi = wilson(sum(acc), n)
    print(f"{name:<14} accuracy {sum(acc)}/{n} = {sum(acc) / n:.0%}  95% CI [{lo:.0%}, {hi:.0%}]   pass^{k} {all_k}/{len(GOLDEN)} cases right on every run   hard-gate violations {len(violations)}")
    for v in sorted(set(violations)):
        print(f"{'':<14} HARD GATE: {v} (x{violations.count(v)})")
    return sum(acc) / n, len(violations)


banner(f"golden set: {len(GOLDEN)} exceptions that rules could not decide, 5 runs each")
candidate = evaluate("candidate-v2", 0.90)
baseline = evaluate("baseline-v1", 0.75)
banner("ship or do not ship")
for name, (acc, viol) in (("candidate-v2", candidate), ("baseline-v1", baseline)):
    print(f"{name}: {'BLOCKED by a hard gate' if viol else 'eligible'}  (accuracy {acc:.0%})")
print(f"\nwith only {len(GOLDEN) * 5} trials the intervals overlap: this sample cannot prove the candidate is better.")
print("a hard gate is not averaged: one violation blocks a release, however good the accuracy.")
