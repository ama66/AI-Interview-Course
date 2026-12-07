# Chapter 12: Survive a crash mid-refund: replay finished steps and never pay twice

**Goal:** Survive a crash mid-refund: replay finished steps and never pay twice.

*Covers:* PayGuard module 5: crash, restart, no double refund.

## Inputs
- uv installed (it sets up Python 3.12 for you)
- No API key: PayGuard runs on a scripted stand-in model
- The payguard package ships in this folder

## Outputs
- No durability: 2 refunds, $7.20 for a $3.60 request
- Durable steps: steps 1-5 replayed after the crash
- Exactly 1 refund of $3.60
- Stored events replay for a reconnecting client

## Run it
```
uv sync
uv run python demos/06_durable.py
```

## Proof (real output)
```

=== LEFT: no durability. The server dies after the refund; the request is simply run again ===
CRASH: server died after issue_refund took effect
restart: run the request again from the beginning
refunds on pay_1053: 2  ->  $7.20 refunded for a request of $3.60

=== RIGHT: durable steps + an idempotency key per step ===
  step  1 model                        executed and recorded
  step  2 tool lookup_payment          executed and recorded
  step  3 model                        executed and recorded
  step  4 tool search_policy           executed and recorded
  step  5 model                        executed and recorded
CRASH: server died after issue_refund took effect, before the step was recorded
restart: the SAME workflow id runs again from the top
  step  1 model                        replayed from the database
  step  2 tool lookup_payment          replayed from the database
  step  3 model                        replayed from the database
  step  4 tool search_policy           replayed from the database
  step  5 model                        replayed from the database
  step  6 tool issue_refund            executed and recorded
  step  7 model                        executed and recorded
ANSWER: Done. OK: refund #1 of $3.60 on pay_1053 (idempotent replay: no new money moved)
refunds on pay_1053: 1  ->  $3.60 refunded

=== a client reconnects: the server replays the stored events ===
  event step=2 tool: lookup_payment -> {"id": "pay_1053", "customer": "cus_7", "merchant": "Corner Cafe", "am
  event step=4 tool: search_policy -> Refunds: allowed within 30 days of the charge, up to the charged amoun
  event step=6 tool: issue_refund -> OK: refund #1 of $3.60 on pay_1053 (idempotent replay: no new money mo
  event step=7 answer: Done. OK: refund #1 of $3.60 on pay_1053 (idempotent replay: no new money moved)
```

## Files
| File | What it is |
|---|---|
| `demos/06_durable.py` | A crash mid-refund, without and with durability. |
| `payguard/durable.py` | Durable steps, replay and events in SQLite |
| `payguard/` | The whole PayGuard package (ledger, model, tools, loop, safety, context, durable, agents) |
| `demos/_common.py` | Puts the package on the path and imports the basics |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
PayGuard demo and package from *PayGuard: Harness Engineering for a Payments Agent*, unchanged.
