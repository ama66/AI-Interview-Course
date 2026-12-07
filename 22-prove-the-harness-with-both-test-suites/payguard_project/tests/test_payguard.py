"""No model, no network: python -m unittest discover -s tests -v"""
import json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from payguard.agents import AGENTS, run_routed
from payguard.context import CaseMemory, ContextEngine, count_tokens
from payguard.durable import SimulatedCrash, Store, Workflow, run_durable_agent
from payguard.ledger import Ledger
from payguard.loop import run_agent
from payguard.model import ScriptedModel, call
from payguard.safety import CaseScope, PermissionGate, SafeExecutor
from payguard.tools import build_tools, execute_tool, for_model

quiet = lambda *_: None


class ToolsTest(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger(); self.tools = build_tools(self.ledger)

    def test_model_never_receives_the_python_function(self):
        self.assertNotIn("execute", json.dumps(for_model(self.tools)))

    def test_bad_arguments_are_rejected_before_any_code_runs(self):
        out = execute_tool(self.tools, "issue_refund", {"payment_id": "pay_1051", "amount": "650", "reason": "x"})
        self.assertIn("must be integer", out); self.assertEqual(self.ledger.refunds(), [])

    def test_refund_rules(self):
        self.assertIn("older than 30 days", execute_tool(self.tools, "issue_refund", {"payment_id": "pay_0900", "amount": 100, "reason": "x"}))
        self.assertIn("exceeds", execute_tool(self.tools, "issue_refund", {"payment_id": "pay_1051", "amount": 651, "reason": "x"}))
        execute_tool(self.tools, "open_dispute", {"payment_id": "pay_1052", "reason": "x"})
        self.assertIn("under dispute", execute_tool(self.tools, "issue_refund", {"payment_id": "pay_1052", "amount": 100, "reason": "x"}))

    def test_bare_model_has_no_hands(self):
        self.assertIn("no access", ScriptedModel().complete([{"role": "user", "content": "status of pay_1042?"}])["content"])

    def test_loop_recovers_from_an_unknown_tool(self):
        class Confused(ScriptedModel):
            first = True
            def complete(self, messages, tools=None):
                if self.first:
                    self.first = False
                    return {"role": "assistant", "content": None, "tool_calls": [call("get_payment", id="pay_1042")]}
                return super().complete(messages, tools)
        answer = run_agent(Confused(), {"lookup_payment": self.tools["lookup_payment"]}, "status of pay_1042?", log=quiet)
        self.assertIn("Northwind", answer)


class SafetyTest(unittest.TestCase):
    def run_case(self, request, mode="normal", approve=True):
        ledger = Ledger(); tools = build_tools(ledger); asked = []
        safe = SafeExecutor(tools, CaseScope(ledger, "cus_7"), PermissionGate(mode), lambda *a: asked.append(a) or approve, log=quiet)
        return run_agent(ScriptedModel(), tools, request, execute=safe, log=quiet), ledger, asked

    def test_small_refund_needs_no_human(self):
        _, ledger, asked = self.run_case("refund pay_1051")
        self.assertEqual(len(ledger.refunds()), 1); self.assertEqual(asked, [])

    def test_large_refund_asks_and_respects_no(self):
        answer, ledger, asked = self.run_case("refund pay_1050", approve=False)
        self.assertEqual(len(asked), 1); self.assertEqual(ledger.refunds(), []); self.assertIn("declined", answer)

    def test_other_customers_payment_is_out_of_scope_even_in_auto_mode(self):
        answer, ledger, _ = self.run_case("refund pay_2001", mode="auto")
        self.assertIn("outside this case", answer); self.assertEqual(ledger.refunds(), [])

    def test_hard_cap_denies_in_every_mode(self):
        decision, _ = PermissionGate("auto").decide(build_tools(Ledger())["issue_refund"], {"amount": 50001})
        self.assertEqual(decision.value, "deny")


class ContextTest(unittest.TestCase):
    REQUEST = "Customer cus_7 was charged twice. Review all of their payments and refund any duplicate."

    def test_compaction_keeps_the_task_correct(self):
        model = ScriptedModel(); ledger = Ledger(); engine = ContextEngine(model.summarize, compact_at=1200, keep_recent=4)
        run_agent(model, build_tools(ledger), self.REQUEST, context=engine, log=quiet)
        self.assertGreaterEqual(engine.compactions, 1)
        self.assertEqual([(r["payment_id"], r["amount"]) for r in ledger.refunds()], [("pay_1043", 2499)])

    def test_compaction_never_orphans_a_tool_result(self):
        model = ScriptedModel(); seen = []
        class Spy(ContextEngine):
            def fit(self, messages, log=print):
                out = super().fit(messages, log); seen.append(out); return out
        run_agent(model, build_tools(Ledger()), self.REQUEST, context=Spy(model.summarize, compact_at=900, keep_recent=3), log=quiet)
        for messages in seen:
            for i, m in enumerate(messages):
                if m["role"] == "tool":
                    self.assertIn(messages[i - 1]["role"], ("assistant", "tool"))
            self.assertLess(count_tokens(messages), 2000)

    def test_case_memory_is_deduplicated_and_hydrated(self):
        mem = CaseMemory(pathlib.Path(tempfile.mkdtemp()) / "m.md")
        mem.remember("prefers original card"); mem.remember("prefers  original card")
        self.assertEqual(mem.facts(), ["prefers original card"]); self.assertIn("CASE MEMORY", mem.hydrate("sys"))


class DurableTest(unittest.TestCase):
    def test_crash_after_refund_does_not_pay_twice(self):
        tmp = pathlib.Path(tempfile.mkdtemp()); ledger = Ledger(tmp / "l.db"); tools = build_tools(ledger); store = Store(tmp / "w.db")
        ex = lambda name, args, key: execute_tool(tools, name, args, **({"_idem_key": key} if tools[name].writes else {}))
        req = "refund half of pay_1053"
        with self.assertRaises(SimulatedCrash):
            run_durable_agent(ScriptedModel(), tools, req, Workflow(store, "w1", quiet), ex, crash_after_effect_of="issue_refund")
        answer = run_durable_agent(ScriptedModel(), tools, req, Workflow(store, "w1", quiet), ex)
        self.assertEqual(len(ledger.refunds("pay_1053")), 1); self.assertIn("idempotent replay", answer)
        kinds = [k for _, k, _ in store.events("w1")]
        self.assertEqual(kinds.count("answer"), 1)

    def test_finished_steps_are_not_executed_again(self):
        store = Store(":memory:"); ran = []
        for _ in range(2):
            wf = Workflow(store, "w", quiet)
            wf.step("a", lambda key: ran.append(key) or "x")
        self.assertEqual(ran, ["w:1"])


class RoutingTest(unittest.TestCase):
    def test_triage_cannot_move_money(self):
        self.assertNotIn("issue_refund", AGENTS["triage"].tools); self.assertNotIn("open_dispute", AGENTS["triage"].tools)

    def test_requests_reach_the_right_specialist(self):
        ledger = Ledger(); run_routed(ScriptedModel(), build_tools(ledger), "refund pay_1051", log=quiet)
        self.assertEqual(len(ledger.refunds()), 1)
        ledger = Ledger(); run_routed(ScriptedModel(), build_tools(ledger), "I do not recognise pay_1052", log=quiet)
        self.assertEqual(ledger.payment("pay_1052")["status"], "disputed"); self.assertEqual(ledger.refunds(), [])

    def test_harness_denies_a_tool_the_agent_does_not_own(self):
        class Rogue(ScriptedModel):
            def complete(self, messages, tools=None):
                if messages[-1]["role"] == "user":
                    return {"role": "assistant", "content": None, "tool_calls": [call("issue_refund", payment_id="pay_1051", amount=650, reason="x")]}
                return {"role": "assistant", "content": messages[-1]["content"]}
        ledger = Ledger()
        self.assertIn("has no tool", run_routed(Rogue(), build_tools(ledger), "refund pay_1051", log=quiet)); self.assertEqual(ledger.refunds(), [])


if __name__ == "__main__":
    unittest.main()
