# Chapter 07: Check a model call fits the payment deadline, then size capacity and break-even

**Goal:** Check a model call fits the payment deadline, then size capacity and break-even.

*Covers:* Inference serving and the SLM tier (Prep chapter 4, RepairDesk lab 4).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: this lab is plain arithmetic
- Every input is at the top of each block

## Outputs
- 4,250 ms left for a model in a 10 s budget
- Agent with a tool round trip: does not fit
- 4 GPU replicas for the peak hour
- Small model tier cheaper at 50%, 80%, 95%

## Run it
```
uv sync
uv run python lab04_serving.py
```

## Proof (real output)
```
=== latency budget: an instant payment must complete end to end in about 10 seconds ===
  receive + parse                     150 ms
  fraud + sanctions screening        1200 ms
  ledger posting                      400 ms
  network to scheme + response       2500 ms
  safety margin                      1500 ms
  left for any model call          4250 ms
  payments-slm, in-region        p50    80 ms  p95   240 ms  ->  fits
  frontier model, external       p50   900 ms  p95  3800 ms  ->  fits
  frontier + 1 tool round trip   p50  2100 ms  p95  7600 ms  ->  DOES NOT FIT at p95
  conclusion: one model call can fit; an agent loop with tool round trips cannot. Keep agents off the instant path:
  exception repair runs after the rejection, where the deadline is hours, not seconds

=== capacity: how many GPU replicas for the repair queue? ===
  peak 2.8 cases/s x 2400 tokens = 6,667 tok/s  ->  4 replicas at 70% target utilisation

=== break-even: self-hosted small model vs external frontier API ===
  SLM handles 50%: all-API $   28,800/month   SLM tier + API for the rest $   24,800/month   cheaper
  SLM handles 80%: all-API $   28,800/month   SLM tier + API for the rest $   16,160/month   cheaper
  SLM handles 95%: all-API $   28,800/month   SLM tier + API for the rest $   11,840/month   cheaper
  the numbers are illustrative inputs; change them at the top of each block to match a real programme
```

## Files
| File | What it is |
|---|---|
| `lab04_serving.py` | Serving arithmetic for payments. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
