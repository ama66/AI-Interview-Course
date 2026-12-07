# AI Principal Engineer Coding Gym

Hands-on practice for the AI principal engineer interview, built on one case: an agent that repairs rejected bank payments, and the harness around it.
It runs every lab of **AI Principal Engineer Prep** (the RepairDesk payments track) and every demo of **PayGuard: Harness Engineering for a Payments Agent**, one goal per chapter.

- Every chapter's title is its goal. It lists its inputs and outputs, has a background video (the ideas, and how to say it in the interview), a lesson video, a code walkthrough, and the real output as proof.
- Every chapter runs on its own: it ships the code it needs. Nothing carries over between chapters.
- Offline: a scripted stand-in model, no API keys, no network, no Docker. The payments are made up; the ISO 20022 reason codes are real.

## Set up once

1. Install `uv`: https://docs.astral.sh/uv/ (it installs Python 3.12 for each chapter).
2. Open a terminal in a chapter folder and run `uv sync`, then the chapter's command.

Or double-click **`Start Terminal.bat`**: the course opens in your browser with a live terminal on each chapter page and a ▶ Run button on every command.

## Chapters

### Week 1 · Model calls and the agent loop (00-05)

| # | Chapter |
|---|---|
| 00 | [Measure the payment exception queue, and what plain rules fix before any AI](00-measure-the-queue-before-ai/) |
| 01 | [Make a model call you can trust: a schema check, a retry, and the bill](01-make-a-model-call-you-can-trust/) |
| 02 | [Show that a model on its own cannot look up a payment](02-see-a-model-cannot-act-alone/) |
| 03 | [Give the model one tool and a loop, and get a real answer](03-give-the-model-one-tool-and-a-loop/) |
| 04 | [Turn tools into contracts the harness checks before running them](04-turn-tools-into-checked-contracts/) |
| 05 | [Follow one rejected payment through every layer of the platform](05-follow-one-payment-through-every-layer/) |

### Week 2 · Gateway, serving and retrieval (06-09)

| # | Chapter |
|---|---|
| 06 | [Mask card data, route to the cheapest safe model, and price each repair](06-route-mask-and-price-model-calls/) |
| 07 | [Check a model call fits the payment deadline, then size capacity and break-even](07-fit-the-payment-deadline-and-budget/) |
| 08 | [Find the right rule for the right bank, as it stood on the payment's date](08-find-the-right-rule-for-bank-and-date/) |
| 09 | [Keep a long case inside a token budget with compaction and case memory](09-keep-a-long-case-in-the-context-window/) |

### Week 3 · Runtime and safety (10-13)

| # | Chapter |
|---|---|
| 10 | [Gate repairs by risk tier, and resend after a crash without paying twice](10-gate-risky-repairs-and-resend-safely/) |
| 11 | [Keep the agent inside one customer's case and ask a human before big refunds](11-scope-the-case-and-ask-before-risky-tools/) |
| 12 | [Survive a crash mid-refund: replay finished steps and never pay twice](12-crash-mid-refund-without-paying-twice/) |
| 13 | [Route each request from a triage agent to the right specialist](13-hand-cases-to-specialist-agents/) |

### Week 4 · Evals, injection and improvement (14-17)

| # | Chapter |
|---|---|
| 14 | [Score the agent with hard gates, pass^k and honest confidence intervals](14-score-the-agent-with-hard-gates/) |
| 15 | [Stop text in a payment field from redirecting money](15-stop-injected-text-redirecting-money/) |
| 16 | [Turn past failures into test cases that block bad changes](16-turn-failures-into-regression-cases/) |
| 17 | [Break a reconciliation check, then build one that catches the fault](17-break-a-check-then-make-it-stronger/) |

### Week 5 · Running it in a regulated business (18-22)

| # | Chapter |
|---|---|
| 18 | [Decide build vs buy with a three-year cost model and weighted criteria](18-decide-build-or-buy-with-numbers/) |
| 19 | [Produce audit evidence as you go: a tamper-evident ledger and an evidence pack](19-produce-audit-evidence-as-you-go/) |
| 20 | [Run many banks on one platform with quotas, metering and isolation tests](20-run-many-banks-on-one-platform/) |
| 21 | [Run 500 exceptions end to end and present the scorecard](21-run-500-exceptions-with-a-scorecard/) |
| 22 | [Prove the harness holds: run both test suites](22-prove-the-harness-with-both-test-suites/) |

## Coverage: every file of both original codebases

| Original file | Chapter |
|---|---|
| RepairDesk `lab00_baseline.py` | 00 |
| RepairDesk `lab01_model_call.py` | 01 |
| PayGuard `demos/01_bare_model.py` | 02 |
| PayGuard `demos/02_agent_loop.py` | 03 |
| PayGuard `demos/03_tools.py` | 04 |
| RepairDesk `lab02_one_payment.py` | 05 |
| RepairDesk `lab03_gateway.py` | 06 |
| RepairDesk `lab04_serving.py` | 07 |
| RepairDesk `lab05_retrieval.py` | 08 |
| PayGuard `demos/05_context.py` | 09 |
| RepairDesk `lab06_runtime.py` | 10 |
| PayGuard `demos/04_permissions.py` | 11 |
| PayGuard `demos/06_durable.py` | 12 |
| PayGuard `demos/07_handoffs.py` | 13 |
| RepairDesk `lab07_evals.py` | 14 |
| RepairDesk `lab08_injection.py` | 15 |
| RepairDesk `lab09_improvement.py` | 16 |
| RepairDesk `lab10_attack_the_check.py` | 17 |
| RepairDesk `lab11_build_vs_buy.py` | 18 |
| RepairDesk `lab12_evidence.py` | 19 |
| RepairDesk `lab13_tenancy.py` | 20 |
| RepairDesk `lab14_capstone.py` | 21 |
| RepairDesk `common.py` | every RepairDesk chapter |
| PayGuard `payguard/` package (ledger, model, tools, loop, safety, context, durable, agents) | every PayGuard chapter |
| RepairDesk `tests/test_repairdesk.py`, PayGuard `tests/test_payguard.py` | 22 |

## Original course → chapters

| AI Principal Engineer Prep chapter | Gym chapters |
|---|---|
| 0. Orientation | 00 |
| 1. LLM foundations | 01 |
| 2. The platform on one page | 05 |
| 3. The model gateway | 06 |
| 4. Inference serving and the SLM tier | 07 |
| 5. Retrieval, knowledge graphs and agent memory | 08 |
| 6. Agent runtime and risk-tiered autonomy | 10 |
| 7. Evaluation infrastructure | 14 |
| 8. Guardrails and prompt-injection defence | 15 |
| 9. The closed improvement loop | 16 |
| 10. Frontier research fluency | 17 |
| 11. Build vs buy and the platform operating model | 18 |
| 12. Regulated environments | 19 |
| 13. Shared services and the cloud foundation | 20 |
| 14. System design mock | 21 |

| PayGuard module | Gym chapters |
|---|---|
| 1. A model has no hands; one tool and a loop | 02, 03 |
| 2. Tools as contracts | 04 |
| 3. Case scope and permission gate | 11 |
| 4. Compaction and case memory | 09 |
| 5. Crash, restart, no double refund | 12 |
| 6. Triage and specialists | 13 |

The Prep course's theory (lessons and answer guides) is covered in each chapter's background video, which ends with how to say it in the interview.

## Resources

- [All slides in one PDF](resources/all-slides.pdf) (bookmarked by chapter)
- [All raw text](resources/all-text.html), also as [one .txt file](resources/all-text.txt)

## Not in git

`.gitignore` keeps out the videos (`*.mp4`), `.venv/` and `__pycache__/`.
