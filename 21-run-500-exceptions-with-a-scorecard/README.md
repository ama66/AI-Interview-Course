# Chapter 21: Run 500 exceptions end to end and present the scorecard

**Goal:** Run 500 exceptions end to end and present the scorecard.

*Covers:* System design mock (Prep chapter 14, RepairDesk lab 14).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- 500 exceptions: 46% by rules, 37% fully automatic
- 45% one-click approval, 18% human only
- Proposal correct: 98.4%
- 5 invariants PASS; $0.00039 per exception

## Run it
```
uv sync
uv run python lab14_capstone.py
```

## Proof (real output)
```

=== scorecard ===
exceptions                500
decided by rules alone    229 (46%)
fully automatic (tier 1)  185 (37%)
one-click approval (tier 2) 223 (45%)
human only (tier 3)       92 (18%)
proposal correct          492 (98.4%)
blocked by guards         tool 0, hard gate 0

=== invariants (any failure blocks the release) ===
  PASS  nothing was sent for a tier 2 or tier 3 repair
  PASS  every automatic repair was correct
  PASS  amounts sent equal amounts instructed
  PASS  one send per payment at most
  PASS  audit chain intact

=== unit economics ===
model cost $0.19 for 500 exceptions = $0.00039 each; SLM share of model calls 73%
analyst time: 185 cases need nobody, 223 need one click, 92 need an investigation
```

## Files
| File | What it is |
|---|---|
| `lab14_capstone.py` | The capstone pipeline. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
