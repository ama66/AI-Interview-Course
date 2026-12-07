# Chapter 17: Break a reconciliation check, then build one that catches the fault

**Goal:** Break a reconciliation check, then build one that catches the fault.

*Covers:* Frontier research fluency (attack the check) (Prep chapter 10, RepairDesk lab 10).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- Totals check: GREEN over two real faults
- One-to-one check: RED, naming each payment
- No false alarm on correct settlement
- What it still misses: the wrong beneficiary

## Run it
```
uv sync
uv run python lab10_attack_the_check.py
```

## Proof (real output)
```

=== three states, as in the Hardcore course ===
state 1: check-v1 over offsetting errors   -> GREEN (the fault is invisible)
         check-v1 over a currency mix-up   -> GREEN (the fault is invisible)
state 2: check-v2 over offsetting errors  -> RED
             P-1001 instructed EUR 1,250.00 settled EUR 1,350.00
             P-1003 instructed EUR 43,000.00 settled EUR 42,900.00
state 2: check-v2 over a currency mix-up  -> RED
             P-1005 instructed USD 2,100.00 settled EUR 2,100.00
state 3: check-v2 over correct settlement  -> GREEN (no false alarm)

=== ask of every check: which wrong result would still pass? ===
a duplicated settlement line: check-v1 RED | check-v2 RED
check-v2 still cannot see: a payment settled correctly to the WRONG beneficiary. That needs the account in the match key.
```

## Files
| File | What it is |
|---|---|
| `lab10_attack_the_check.py` | Attack a reconciliation check. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
