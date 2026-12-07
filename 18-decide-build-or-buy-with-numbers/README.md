# Chapter 18: Decide build vs buy with a three-year cost model and weighted criteria

**Goal:** Decide build vs buy with a three-year cost model and weighted criteria.

*Covers:* Build vs buy and the platform operating model (Prep chapter 11, RepairDesk lab 11).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: this lab is plain arithmetic
- Every assumption is at the top of the file

## Outputs
- 3-year net: buy $40.05m, build $46.33m, hybrid $49.52m
- Weighted: buy 2.57, build 4.45, hybrid 4.41
- Recommendation on these inputs: build

## Run it
```
uv sync
uv run python lab11_build_vs_buy.py
```

## Proof (real output)
```
=== 3-year cost and benefit (10,000,000 exceptions a year, manual cost $4.20 a case) ===
buy: vendor repair module          cost $ 4.75m   saving $ 44.80m   net $ 40.05m   live in 4 months
build on the client platform       cost $ 3.72m   saving $ 50.05m   net $ 46.33m   live in 10 months
hybrid: buy gateway, build agent   cost $ 3.26m   saving $ 52.78m   net $ 49.52m   live in 7 months

=== the decision is not only money: weighted criteria (1 = worst, 5 = best) ===
buy: vendor repair module          4.2  4.3  1.0  2.0  1.0   weighted 2.57
build on the client platform       4.7  1.8  5.0  5.0  5.0   weighted 4.45
hybrid: buy gateway, build agent   5.0  3.1  5.0  4.0  4.0   weighted 4.41
criteria order: net value, time to value, data stays in the client's boundary, low lock-in, differentiating for the client
recommendation on these inputs: build on the client platform
every number above is an assumption to be replaced with the client's own; the method is what you defend in the room
```

## Files
| File | What it is |
|---|---|
| `lab11_build_vs_buy.py` | Build vs buy as arithmetic. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
