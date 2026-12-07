# Chapter 05: Follow one rejected payment through every layer of the platform

**Goal:** Follow one rejected payment through every layer of the platform.

*Covers:* The platform on one page (Prep chapter 2, RepairDesk lab 2).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- P-1005 through 7 layers, one line each
- ADD_ADDRESS is tier 2: a second person approves
- A 6-entry audit trail, chain intact

## Run it
```
uv sync
uv run python lab02_one_payment.py
```

## Proof (real output)
```
exception: P-1005 USD 2,100.00 to Harbor LLC, rejected BE04 (MissingCreditorAddress)

1 INTAKE      rules first: no certain rule -> investigate
2 GATEWAY     data class: customer-confidential -> in-region model only; route = payments-slm
3 RUNTIME     model proposes: ADD_ADDRESS (confidence 0.76)
4 TOOLS       lookup_master_record('Harbor LLC') -> 12 Quay Street, Bristol BS1 4DJ, GB
5 AUTONOMY    ADD_ADDRESS is tier 2: needs a second person (four-eyes)
6 EXECUTE     resubmit with creditor address, idempotency key P-1005:repair:1
7 EVIDENCE     6 entries, chain intact

the audit trail, produced as a by-product:
  1 intake  exception.received   {'msg_id': 'P-1005', 'reason': 'BE04'}
  2 gateway model.routed         {'model': 'payments-slm', 'data_class': 'confidential'}
  3 agent   repair.proposed      {'repair': 'ADD_ADDRESS', 'confidence': 0.76}
  4 tool    master.lookup        {'creditor': 'Harbor LLC', 'found': True}
  5 human   repair.approved      {'by': 'ops.analyst.2', 'repair': 'ADD_ADDRESS'}
  6 tool    payment.resubmitted  {'key': 'P-1005:repair:1', 'amount': 210000, 'ccy': 'USD'}
```

## Files
| File | What it is |
|---|---|
| `lab02_one_payment.py` | One payment through the platform. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
