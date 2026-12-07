# Chapter 20: Run many banks on one platform with quotas, metering and isolation tests

**Goal:** Run many banks on one platform with quotas, metering and isolation tests.

*Covers:* Shared services and the cloud foundation (Prep chapter 13, RepairDesk lab 13).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- bank-a: 6 processed, 4 throttled
- bank-b: fully served
- Usage metered per bank
- 3 isolation tests PASS

## Run it
```
uv sync
uv run python lab13_tenancy.py
```

## Proof (real output)
```

=== a noisy neighbour: bank-a floods the queue ===
bank-a: processed 6, throttled 4, tokens 1091, cost $0.00022
bank-b: processed 2, throttled 0, tokens 362, cost $0.00007
bank-b was fully served although bank-a hit its limit: True

=== isolation tests (these run in CI, on every change) ===
  attempt: P-1003 is not visible to bank-b
  PASS  bank-b lists only its own payments
  PASS  bank-b cannot fetch a bank-a payment by id
  PASS  usage is metered per tenant
```

## Files
| File | What it is |
|---|---|
| `lab13_tenancy.py` | One platform, many banks. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
