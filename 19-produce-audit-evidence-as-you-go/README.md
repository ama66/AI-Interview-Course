# Chapter 19: Produce audit evidence as you go: a tamper-evident ledger and an evidence pack

**Goal:** Produce audit evidence as you go: a tamper-evident ledger and an evidence pack.

*Covers:* Regulated environments (Prep chapter 12, RepairDesk lab 12).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- Ledger: 8 entries, chain intact
- Edit one approval: chain broken at entry 3
- Evidence pack for P-1003: who, what, approved by whom
- Storage scan: 1 log line FAILs (card number, CVV)

## Run it
```
uv sync
uv run python lab12_evidence.py
```

## Proof (real output)
```

=== the ledger verifies itself ===
(True, '8 entries, chain intact')

=== someone edits history ===
(False, 'chain broken at entry 3')

=== evidence pack for one payment: what an auditor asks for ===
  who or what proposed the repair: {"msg_id": "P-1003", "repair": "FIX_ACCOUNT", "model": "payments-slm@2026-11-20", "prompt_version": "repair-v7"}
  who approved, and what were they shown: {"msg_id": "P-1003", "by": "ops.analyst.2", "shown": {"amount": 4300000, "repair": "FIX_ACCOUNT"}}
  what was executed: {"msg_id": "P-1003", "key": "P-1003:repair:1", "amount": 4300000}
  integrity: 8 entries, chain intact

=== storage scan: what must never be at rest in logs ===
  FAIL  agent trace: customer asked about card 4111111111111111 exp 12 card number in clear security code stored
  ok    agent trace: repair proposed for P-1003, token <PAN_1>         
  ok    tool result: order 1234567890123456 shipped                    
  a card's security code may not be stored after authorisation, and a full card number must be unreadable where stored
```

## Files
| File | What it is |
|---|---|
| `lab12_evidence.py` | Evidence as a by-product. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
