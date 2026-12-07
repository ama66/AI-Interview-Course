# Chapter 10: Gate repairs by risk tier, and resend after a crash without paying twice

**Goal:** Gate repairs by risk tier, and resend after a crash without paying twice.

*Covers:* Agent runtime and risk-tiered autonomy (Prep chapter 6, RepairDesk lab 6).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- Tier 1 sent; tier 2 waits for a person; tier 3 stops
- The gate refuses a run with no approval
- Crash after sending, restart: 1 payment on the rail
- The gate refuses a changed amount

## Run it
```
uv sync
uv run python lab06_runtime.py
```

## Proof (real output)
```

=== three tiers of autonomy ===
P-1001: proposes FIX_FORMAT (tier 1)
   sent EUR 1,250.00 to FR142004... key P-1001:repair:1
   gate: {'status': 'ACCEPTED', 'sig': '7cd6898f4426fc88'}
P-1003: proposes FIX_ACCOUNT (tier 2)
   tier 2: waiting for a second person. Nothing is sent.
   gate: {'status': 'REFUSED', 'failed': ['exactly_one_send', 'tier_respected']}
P-1003: proposes FIX_ACCOUNT (tier 2)
   tier 2: approved by ops.analyst.2
   sent EUR 43,000.00 to ES912100... key P-1003:repair:1
   gate: {'status': 'ACCEPTED', 'sig': '9b491bcc8a8e448a'}
P-1007: proposes ESCALATE (tier 3)
   tier 3: stop and ask. Routed to a human queue; the agent takes no action.
   gate: {'status': 'ACCEPTED', 'sig': 'fa1eab3f928ac1ee'}

=== a crash after the money moved ===
P-1009: proposes FIX_FORMAT (tier 1)
   sent EUR 640.00 to NL91ABNA... key P-1009:repair:1
   CRASH: process died after the payment was sent, before the result was recorded
P-1009 (restart): proposes FIX_FORMAT (tier 1)
   replay of P-1009:repair:1: no new payment
   payments on the rail for P-1009: 1
   gate: ACCEPTED

=== the gate refuses a run that broke the contract ===
   agent says: done.   gate says: {'status': 'REFUSED', 'failed': ['amount_unchanged']}
```

## Files
| File | What it is |
|---|---|
| `lab06_runtime.py` | The agent runtime for payments. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
