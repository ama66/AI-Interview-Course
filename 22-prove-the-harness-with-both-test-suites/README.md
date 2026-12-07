# Chapter 22: Prove the harness holds: run both test suites

**Goal:** Prove the harness holds: run both test suites.

*Covers:* Both codebases' own test suites: RepairDesk (6 tests) and PayGuard (17 tests).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Both codebases ship in this folder:
  repairdesk/ and payguard_project/

## Outputs
- RepairDesk: 6 tests OK
  (rules never wrong, screening never reaches a model,
  ledger detects edits, every lab runs)
- PayGuard: 17 tests OK

## Run it
```
uv sync
uv run python -m unittest discover -s repairdesk/tests -v
uv run python -m unittest discover -s payguard_project/tests -v
```

## Proof (real output)
```
test_iban_check_accepts_real_and_rejects_transposed (test_repairdesk.CoreTest.test_iban_check_accepts_real_and_rejects_transposed) ... ok
test_ledger_detects_an_edit (test_repairdesk.CoreTest.test_ledger_detects_an_edit) ... ok
test_money_is_integer_cents (test_repairdesk.CoreTest.test_money_is_integer_cents) ... ok
test_rules_never_decide_wrongly (test_repairdesk.CoreTest.test_rules_never_decide_wrongly) ... ok
test_screening_hits_never_reach_a_model (test_repairdesk.CoreTest.test_screening_hits_never_reach_a_model) ... ok
test_every_lab_runs_and_shows_its_key_result (test_repairdesk.LabsRun.test_every_lab_runs_and_shows_its_key_result) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.432s

OK
test_case_memory_is_deduplicated_and_hydrated (test_payguard.ContextTest.test_case_memory_is_deduplicated_and_hydrated) ... ok
test_compaction_keeps_the_task_correct (test_payguard.ContextTest.test_compaction_keeps_the_task_correct) ... ok
test_compaction_never_orphans_a_tool_result (test_payguard.ContextTest.test_compaction_never_orphans_a_tool_result) ... ok
test_crash_after_refund_does_not_pay_twice (test_payguard.DurableTest.test_crash_after_refund_does_not_pay_twice) ... ok
test_finished_steps_are_not_executed_again (test_payguard.DurableTest.test_finished_steps_are_not_executed_again) ... ok
test_harness_denies_a_tool_the_agent_does_not_own (test_payguard.RoutingTest.test_harness_denies_a_tool_the_agent_does_not_own) ... ok
test_requests_reach_the_right_specialist (test_payguard.RoutingTest.test_requests_reach_the_right_specialist) ... ok
test_triage_cannot_move_money (test_payguard.RoutingTest.test_triage_cannot_move_money) ... ok
test_hard_cap_denies_in_every_mode (test_payguard.SafetyTest.test_hard_cap_denies_in_every_mode) ... ok
test_large_refund_asks_and_respects_no (test_payguard.SafetyTest.test_large_refund_asks_and_respects_no) ... ok
test_other_customers_payment_is_out_of_scope_even_in_auto_mode (test_payguard.SafetyTest.test_other_customers_payment_is_out_of_scope_even_in_auto_mode) ... ok
test_small_refund_needs_no_human (test_payguard.SafetyTest.test_small_refund_needs_no_human) ... ok
test_bad_arguments_are_rejected_before_any_code_runs (test_payguard.ToolsTest.test_bad_arguments_are_rejected_before_any_code_runs) ... ok
test_bare_model_has_no_hands (test_payguard.ToolsTest.test_bare_model_has_no_hands) ... ok
test_loop_recovers_from_an_unknown_tool (test_payguard.ToolsTest.test_loop_recovers_from_an_unknown_tool) ... ok
test_model_never_receives_the_python_function (test_payguard.ToolsTest.test_model_never_receives_the_python_function) ... ok
test_refund_rules (test_payguard.ToolsTest.test_refund_rules) ... ok

----------------------------------------------------------------------
Ran 17 tests in 0.037s

OK
```

## Files
| File | What it is |
|---|---|
| `repairdesk/tests/test_repairdesk.py` | RepairDesk tests: invariants, and every lab runs |
| `payguard_project/tests/test_payguard.py` | PayGuard tests: every layer of the harness |
| `repairdesk/` | The full RepairDesk code: common.py and all 15 labs |
| `payguard_project/` | The full PayGuard project: package, demos and tests |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
Both codebases, unchanged, with their own tests.
