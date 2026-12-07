"""LAB 4 - Serving economics for payments: can the model answer inside the payment's deadline, and at what cost?"""
import math

print("=== latency budget: an instant payment must complete end to end in about 10 seconds ===")
BUDGET_MS = 10_000
steps = [("receive + parse", 150), ("fraud + sanctions screening", 1200), ("ledger posting", 400), ("network to scheme + response", 2500), ("safety margin", 1500)]
left = BUDGET_MS - sum(ms for _, ms in steps)
for name, ms in steps:
    print(f"  {name:<32} {ms:>6} ms")
print(f"  left for any model call        {left:>6} ms")
for name, p50, p95 in [("payments-slm, in-region", 80, 240), ("frontier model, external", 900, 3800), ("frontier + 1 tool round trip", 2100, 7600)]:
    print(f"  {name:<30} p50 {p50:>5} ms  p95 {p95:>5} ms  ->  {'fits' if p95 <= left else 'DOES NOT FIT at p95'}")
print("  conclusion: one model call can fit; an agent loop with tool round trips cannot. Keep agents off the instant path:\n  exception repair runs after the rejection, where the deadline is hours, not seconds")

print("\n=== capacity: how many GPU replicas for the repair queue? ===")
exceptions_per_day, peak_share, tokens_per_case, tok_per_s_per_replica = 40_000, 0.25, 2_400, 2_500
peak_per_s = exceptions_per_day * peak_share / 3600           # a quarter of the day's volume in the peak hour
need = peak_per_s * tokens_per_case / tok_per_s_per_replica
print(f"  peak {peak_per_s:.1f} cases/s x {tokens_per_case} tokens = {peak_per_s * tokens_per_case:,.0f} tok/s  ->  {math.ceil(need / 0.7)} replicas at 70% target utilisation")

print("\n=== break-even: self-hosted small model vs external frontier API ===")
gpu_month, api_per_1k = 2_600.0, 0.010
for share in (0.5, 0.8, 0.95):
    monthly_tokens = exceptions_per_day * 30 * tokens_per_case
    api_only = monthly_tokens / 1000 * api_per_1k
    mixed = math.ceil(need / 0.7) * gpu_month + monthly_tokens * (1 - share) / 1000 * api_per_1k
    print(f"  SLM handles {share:.0%}: all-API ${api_only:>9,.0f}/month   SLM tier + API for the rest ${mixed:>9,.0f}/month   {'cheaper' if mixed < api_only else 'NOT cheaper'}")
print("  the numbers are illustrative inputs; change them at the top of each block to match a real programme")
