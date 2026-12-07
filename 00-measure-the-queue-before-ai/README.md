# Chapter 00: Measure the payment exception queue, and what plain rules fix before any AI

**Goal:** look at this morning's queue of rejected payments and measure how many plain code fixes with certainty, before any AI is involved. That number is the baseline every later chapter has to beat.

## Inputs
- `uv` (it installs Python 3.12 for this chapter)
- Nothing else: no API key, no network, no Docker. The 12 rejected payments are in `common.py`.

## Outputs
- The queue: 12 rejected payments for 2 client banks, each with a real ISO 20022 reason code
- IBAN (mod 97) and BIC checks that are plain arithmetic
- The baseline: 5 of 12 decided by rules, all correct
- What is left for an agent: 7 payments, EUR 56,580.00 at stake

## Run it
```
uv sync
uv run python lab00_baseline.py
```

## Proof
```
resolved by rules: 5 of 12 (41%), all correct: True
left for investigation by reason: {'AC01': 1, 'AM05': 1, 'BE04': 2, 'AC04': 2, 'MS03': 1}
value at stake in the remaining queue: EUR 56,580.00
```

## Files
| File | What it is |
|---|---|
| `lab00_baseline.py` | The lab: the queue, the validators, the baseline |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, the stand-in model |
| `pyproject.toml`, `uv.lock` | This chapter's Python setup (no packages needed) |

## Source
RepairDesk lab 0 from *AI Principal Engineer Prep* (payments track), unchanged.
