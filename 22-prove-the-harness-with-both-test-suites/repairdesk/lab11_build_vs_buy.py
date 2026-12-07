"""LAB 11 - Build vs buy as arithmetic: a three-year cost model and a weighted decision, with the assumptions on top."""
YEARS = 3
exceptions_per_year = 40_000 * 250            # 40k a day, 250 business days
manual_cost_per_case, auto_rate_target = 4.20, 0.55

options = {
    "buy: vendor repair module": dict(setup=400_000, per_year=650_000, per_case=0.09, auto_rate=0.40, months_to_live=4, data_leaves=True, lock_in=4),
    "build on the client platform": dict(setup=1_900_000, per_year=520_000, per_case=0.012, auto_rate=0.55, months_to_live=10, data_leaves=False, lock_in=1),
    "hybrid: buy gateway, build agent": dict(setup=1_100_000, per_year=560_000, per_case=0.02, auto_rate=0.52, months_to_live=7, data_leaves=False, lock_in=2),
}
print(f"=== {YEARS}-year cost and benefit ({exceptions_per_year:,} exceptions a year, manual cost ${manual_cost_per_case:.2f} a case) ===")
rows = {}
for name, o in options.items():
    live_years = YEARS - o["months_to_live"] / 12
    cost = o["setup"] + o["per_year"] * YEARS + o["per_case"] * exceptions_per_year * live_years
    saving = exceptions_per_year * live_years * o["auto_rate"] * manual_cost_per_case
    rows[name] = (cost, saving)
    print(f"{name:<34} cost ${cost / 1e6:5.2f}m   saving ${saving / 1e6:6.2f}m   net ${(saving - cost) / 1e6:6.2f}m   live in {o['months_to_live']} months")

print("\n=== the decision is not only money: weighted criteria (1 = worst, 5 = best) ===")
WEIGHTS = {"net value": 0.30, "time to value": 0.15, "data stays in the client's boundary": 0.25, "low lock-in": 0.10, "differentiating for the client": 0.20}
best_net = max(s - c for c, s in rows.values())
scores = {}
for name, o in options.items():
    c, s = rows[name]
    crit = {"net value": 1 + 4 * (s - c) / best_net, "time to value": 6 - min(5, o["months_to_live"] / 2.4),
            "data stays in the client's boundary": 1 if o["data_leaves"] else 5, "low lock-in": 6 - o["lock_in"],
            "differentiating for the client": {"buy": 1, "build": 5, "hybrid": 4}[name.split(":")[0].split()[0]]}
    scores[name] = sum(WEIGHTS[k] * v for k, v in crit.items())
    print(f"{name:<34} " + "  ".join(f"{v:.1f}" for v in crit.values()) + f"   weighted {scores[name]:.2f}")
print("criteria order:", ", ".join(WEIGHTS))
print("recommendation on these inputs:", max(scores, key=scores.get))
print("every number above is an assumption to be replaced with the client's own; the method is what you defend in the room")
