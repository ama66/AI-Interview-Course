# Chapter 01: Make a model call you can trust: a schema check, a retry, and the bill

**Goal:** Make a model call you can trust: a schema check, a retry, and the bill.

*Covers:* LLM foundations (Prep chapter 1, RepairDesk lab 1).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- 3 payments classified, every answer checked
- 2 bad answers rejected, then fixed on retry
- The bill: 5 calls, 975 tokens, $0.0097

## Run it
```
uv sync
uv run python lab01_model_call.py
```

## Proof (real output)
```

=== structured output, validated before use ===
P-1005 BE04: {"repair": "ADD_ADDRESS", "confidence": 0.76, "why": "MissingCreditorAddress"}  (attempts: 1)
   attempt 1: REJECTED (FIX_ACCOUNT needs a new_iban that passes the IBAN check); the error is sent back to the model
P-1003 AC01: {"repair": "FIX_ACCOUNT", "confidence": 0.91, "why": "IncorrectAccountNumber", "new_iban": "ES9121000418450200051332"}  (attempts: 2)
   attempt 1: REJECTED (repair must be one of ['FIX_FORMAT', 'ADD_ADDRESS', 'FIX_ACCOUNT', 'CANCEL_DUPLICATE', 'RETURN_TO_ORIGINATOR', 'ESCALATE']); the error is sent back to the model
P-1006 AC04: {"repair": "RETURN_TO_ORIGINATOR", "confidence": 0.99, "why": "ClosedAccountNumber"}  (attempts: 2)

=== the bill ===
calls: 5   tokens: 975   cost: $0.0097   retries cost tokens too
```

## Files
| File | What it is |
|---|---|
| `lab01_model_call.py` | Checked model calls with retry and cost. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
