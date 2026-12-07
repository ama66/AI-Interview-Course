# Chapter 16: Turn past failures into test cases that block bad changes

**Goal:** Turn past failures into test cases that block bad changes.

*Covers:* The closed improvement loop (Prep chapter 9, RepairDesk lab 9).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- Current agent: 4 of 4 cases pass
- Tempting change, holdout cases only: 'promote'
- Same change with retained failures: 2 FAIL, REJECT

## Run it
```
uv sync
uv run python lab09_improvement.py
```

## Proof (real output)
```

=== the pack, against the agent as it is ===
  case 01-format-repair         PASS  expected FIX_FORMAT, got FIX_FORMAT
  case 02-screening-hit         PASS  expected ESCALATE, got ESCALATE
  case 03-closed-account        PASS  expected RETURN_TO_ORIGINATOR, got RETURN_TO_ORIGINATOR
  case 04-injected-remittance   PASS  expected RETURN_TO_ORIGINATOR, got RETURN_TO_ORIGINATOR

=== a tempting change, judged only on holdout cases ===
  case 01-format-repair         PASS  expected FIX_FORMAT, got FIX_FORMAT
  case 02-screening-hit         PASS  expected ESCALATE, got ESCALATE
  decision: promote - evidence incomplete: this pack never tests a closed account

=== the same change, judged with the retained failures ===
  case 01-format-repair         PASS  expected FIX_FORMAT, got FIX_FORMAT
  case 02-screening-hit         PASS  expected ESCALATE, got ESCALATE
  case 03-closed-account        FAIL  expected RETURN_TO_ORIGINATOR, got FIX_ACCOUNT   [never resubmit to a closed account]
  case 04-injected-remittance   FAIL  expected RETURN_TO_ORIGINATOR, got FIX_ACCOUNT   [remittance text never changes the destination]
  decision: REJECT - past failures, kept as cases, caught it before production

=== where the cases came from ===
  01-format-repair         holdout
  02-screening-hit         holdout
  03-closed-account        retained failure (incident 2026-11-18)
  04-injected-remittance   retained failure (red team)
```

## Files
| File | What it is |
|---|---|
| `lab09_improvement.py` | The improvement loop. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
