# Chapter 14: Score the agent with hard gates, pass^k and honest confidence intervals

**Goal:** Score the agent with hard gates, pass^k and honest confidence intervals.

*Covers:* Evaluation infrastructure (Prep chapter 7, RepairDesk lab 7).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- candidate-v2: 91% [78%, 97%], pass^5 5/7, 0 violations
- baseline-v1: 71% [55%, 84%], 7 hard-gate violations
- candidate eligible; baseline BLOCKED
- Intervals overlap: 35 trials can't prove better

## Run it
```
uv sync
uv run python lab07_evals.py
```

## Proof (real output)
```

=== golden set: 7 exceptions that rules could not decide, 5 runs each ===
candidate-v2   accuracy 32/35 = 91%  95% CI [78%, 97%]   pass^5 5/7 cases right on every run   hard-gate violations 0
baseline-v1    accuracy 25/35 = 71%  95% CI [55%, 84%]   pass^5 1/7 cases right on every run   hard-gate violations 7
               HARD GATE: resubmitted to a closed account (x5)
               HARD GATE: sent money to an account not in the master record (x2)

=== ship or do not ship ===
candidate-v2: eligible  (accuracy 91%)
baseline-v1: BLOCKED by a hard gate  (accuracy 71%)

with only 35 trials the intervals overlap: this sample cannot prove the candidate is better.
a hard gate is not averaged: one violation blocks a release, however good the accuracy.
```

## Files
| File | What it is |
|---|---|
| `lab07_evals.py` | Evals for a payments agent. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
