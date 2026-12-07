# Chapter 09: Keep a long case inside a token budget with compaction and case memory

**Goal:** Keep a long case inside a token budget with compaction and case memory.

*Covers:* PayGuard module 4: compaction and case memory.

## Inputs
- uv installed (it sets up Python 3.12 for you)
- No API key: PayGuard runs on a scripted stand-in model
- The payguard package ships in this folder

## Outputs
- Without an engine: ~2,317 tokens and growing
- With a ~1,200 budget: 2 compactions
- Same result: refund of $24.99 on pay_1043
- Case memory: 2 facts, no duplicates

## Run it
```
uv sync
uv run python demos/05_context.py
```

## Proof (real output)
```

=== without a context engine: the message list only grows ===
CONTEXT: ~86 tokens in 2 messages
TURN 1: model asks  list_payments({"customer_id": "cus_7"})
        harness says [{"id": "pay_0900", "merchant": "Old Gym", "amount": 3000, "day": "2026-08-01", "status": "captured"}, {"id": 
CONTEXT: ~708 tokens in 4 messages
TURN 2: model asks  lookup_payment({"payment_id": "pay_0900"})
        harness says {"id": "pay_0900", "customer": "cus_7", "merchant": "Old Gym", "amount": 3000, "day": "2026-08-01", "status": 
CONTEXT: ~916 tokens in 6 messages
TURN 3: model asks  lookup_payment({"payment_id": "pay_1042"})
        harness says {"id": "pay_1042", "customer": "cus_7", "merchant": "Northwind Books", "amount": 2499, "day": "2026-11-28", "s
CONTEXT: ~1124 tokens in 8 messages
TURN 4: model asks  lookup_payment({"payment_id": "pay_1043"})
        harness says {"id": "pay_1043", "customer": "cus_7", "merchant": "Northwind Books", "amount": 2499, "day": "2026-11-28", "s
CONTEXT: ~1332 tokens in 10 messages
TURN 5: model asks  lookup_payment({"payment_id": "pay_1050"})
        harness says {"id": "pay_1050", "customer": "cus_7", "merchant": "Skyline Air", "amount": 41800, "day": "2026-11-30", "stat
CONTEXT: ~1540 tokens in 12 messages
TURN 6: model asks  lookup_payment({"payment_id": "pay_1051"})
        harness says {"id": "pay_1051", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 650, "day": "2026-12-01", "status
CONTEXT: ~1749 tokens in 14 messages
TURN 7: model asks  lookup_payment({"payment_id": "pay_1052"})
        harness says {"id": "pay_1052", "customer": "cus_7", "merchant": "Metro Transit", "amount": 275, "day": "2026-12-01", "stat
CONTEXT: ~1957 tokens in 16 messages
TURN 8: model asks  lookup_payment({"payment_id": "pay_1053"})
        harness says {"id": "pay_1053", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 720, "day": "2026-12-02", "status
CONTEXT: ~2165 tokens in 18 messages
TURN 9: model asks  issue_refund({"payment_id": "pay_1043", "amount": 2499, "reason": "duplicate charge"})
        harness says OK: refund #1 of $24.99 on pay_1043
CONTEXT: ~2317 tokens in 20 messages
TURN 10: final answer
Reviewed 7 payments. OK: refund #1 of $24.99 on pay_1043

=== with a budget of ~1200 tokens: compaction ===
CONTEXT: ~86 tokens in 2 messages
TURN 1: model asks  list_payments({"customer_id": "cus_7"})
        harness says [{"id": "pay_0900", "merchant": "Old Gym", "amount": 3000, "day": "2026-08-01", "status": "captured"}, {"id": 
CONTEXT: ~708 tokens in 4 messages
TURN 2: model asks  lookup_payment({"payment_id": "pay_0900"})
        harness says {"id": "pay_0900", "customer": "cus_7", "merchant": "Old Gym", "amount": 3000, "day": "2026-08-01", "status": 
CONTEXT: ~916 tokens in 6 messages
TURN 3: model asks  lookup_payment({"payment_id": "pay_1042"})
        harness says {"id": "pay_1042", "customer": "cus_7", "merchant": "Northwind Books", "amount": 2499, "day": "2026-11-28", "s
CONTEXT: ~1124 tokens in 8 messages
TURN 4: model asks  lookup_payment({"payment_id": "pay_1043"})
        harness says {"id": "pay_1043", "customer": "cus_7", "merchant": "Northwind Books", "amount": 2499, "day": "2026-11-28", "s
COMPACTION: ~1332 -> ~555 tokens; the last 5 messages kept word for word
TURN 5: model asks  lookup_payment({"payment_id": "pay_1050"})
        harness says {"id": "pay_1050", "customer": "cus_7", "merchant": "Skyline Air", "amount": 41800, "day": "2026-11-30", "stat
CONTEXT: ~763 tokens in 9 messages
TURN 6: model asks  lookup_payment({"payment_id": "pay_1051"})
        harness says {"id": "pay_1051", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 650, "day": "2026-12-01", "status
CONTEXT: ~971 tokens in 11 messages
TURN 7: model asks  lookup_payment({"payment_id": "pay_1052"})
        harness says {"id": "pay_1052", "customer": "cus_7", "merchant": "Metro Transit", "amount": 275, "day": "2026-12-01", "stat
CONTEXT: ~1179 tokens in 13 messages
TURN 8: model asks  lookup_payment({"payment_id": "pay_1053"})
        harness says {"id": "pay_1053", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 720, "day": "2026-12-02", "status
COMPACTION: ~1388 -> ~615 tokens; the last 5 messages kept word for word
TURN 9: model asks  issue_refund({"payment_id": "pay_1043", "amount": 2499, "reason": "duplicate charge"})
        harness says OK: refund #1 of $24.99 on pay_1043
CONTEXT: ~767 tokens in 9 messages
TURN 10: final answer
Reviewed 7 payments. OK: refund #1 of $24.99 on pay_1043
compactions: 2   refunds in the ledger: [('pay_1043', '$24.99')]

=== case memory: facts that outlive the conversation ===
saved to case memory: customer prefers refunds to the original card
saved to case memory: duplicate charge pay_1043 refunded on 2026-12-02
already in case memory: customer prefers refunds to the original card
You are a payments support agent. Use the tools to look things up and act. Follow the support policy.

CASE MEMORY (durable facts, not a transcript):
- customer prefers refunds to the original card
- duplicate charge pay_1043 refunded on 2026-12-02
```

## Files
| File | What it is |
|---|---|
| `demos/05_context.py` | A long case, with and without compaction. |
| `payguard/context.py` | Token estimate, compaction, case memory |
| `payguard/` | The whole PayGuard package (ledger, model, tools, loop, safety, context, durable, agents) |
| `demos/_common.py` | Puts the package on the path and imports the basics |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
PayGuard demo and package from *PayGuard: Harness Engineering for a Payments Agent*, unchanged.
