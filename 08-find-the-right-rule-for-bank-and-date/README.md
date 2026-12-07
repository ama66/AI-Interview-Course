# Chapter 08: Find the right rule for the right bank, as it stood on the payment's date

**Goal:** Find the right rule for the right bank, as it stood on the payment's date.

*Covers:* Retrieval, knowledge graphs and agent memory (Prep chapter 5, RepairDesk lab 5).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- 'BE04' found by keyword; a plain-English query by meaning
- Oct 15 payment gets rule v1; Dec 1 gets v2
- Each bank sees only its own house rule
- Leak test: PASS

## Run it
```
uv sync
uv run python lab05_retrieval.py
```

## Proof (real output)
```

=== exact codes need keyword search; meaning needs the dense side ===
query: 'BE04'
   0.141 R-BE04-v2  BE04 missing creditor address. A structured creditor address is mandatory for cross-bo
query: "the beneficiary's account was shut down"
   0.272 R-AC04-v1  AC04 closed account number. Do not guess a new account. Return the funds to the origin
   0.222 R-AC01-v1  AC01 incorrect account number. Check the IBAN with the mod 97 test. If only spacing or

=== the rule in force on the payment's date, not today's ===
value date 2026-10-15: R-BE04-v1 (effective 2025-01-01) -> ional for domestic payments. Resubmit without change....
value date 2026-12-01: R-BE04-v2 (effective 2026-11-01) -> tructured creditor address is mandatory for cross-border payments. Add...

=== tenant scope: a house rule never crosses clients ===
bank-a can retrieve house rules: ['R-LIMIT-a']
bank-b can retrieve house rules: ['R-LIMIT-b']
leak test (bank-b sees bank-a's rule): PASS
```

## Files
| File | What it is |
|---|---|
| `lab05_retrieval.py` | Retrieval for payments. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
