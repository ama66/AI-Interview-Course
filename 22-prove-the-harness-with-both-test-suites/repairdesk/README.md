# RepairDesk: the payments track labs

Fifteen small Python labs, one per chapter of the *AI Principal Engineer Prep* course, all on one case:
an agent that investigates and repairs rejected bank payments for a client's payment-operations team.

Standard library only. Python 3.11 or newer. A deterministic mock model: no API key, no network, no cost.
No real payment system, message or customer is involved; the reason codes (AC01, AC04, RC01, BE04, AM05, AG01, MS03)
are real ISO 20022 codes with simplified meanings.

    python lab00_baseline.py          0  the queue, and what rules do before any AI
    python lab01_model_call.py        1  schema, validation, retry, cost
    python lab02_one_payment.py       2  one exception through every layer
    python lab03_gateway.py           3  data classes, tokenization, cascade, unit cost
    python lab04_serving.py           4  latency budget, capacity, break-even
    python lab05_retrieval.py         5  hybrid search, effective dates, tenant scope
    python lab06_runtime.py           6  risk tiers, done contract and gate, idempotent resend
    python lab07_evals.py             7  hard gates, pass^k, confidence intervals
    python lab08_injection.py         8  injection in a remittance field
    python lab09_improvement.py       9  retained failure cases judge a change
    python lab10_attack_the_check.py 10  a reconciliation check, attacked and strengthened
    python lab11_build_vs_buy.py     11  three-year cost model and weighted decision
    python lab12_evidence.py         12  tamper-evident ledger, evidence pack, storage scan
    python lab13_tenancy.py          13  quotas, metering, isolation tests
    python lab14_capstone.py         14  500 exceptions end to end, with a scorecard
    python -m unittest discover -s tests -v

The cost, volume and latency figures in labs 4, 11 and 14 are illustrative inputs, not data from any bank.
