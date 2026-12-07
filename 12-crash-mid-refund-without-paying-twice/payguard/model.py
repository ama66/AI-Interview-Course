"""Two interchangeable models behind one method: complete(messages, tools) -> the next assistant message.

ScriptedModel is a deterministic stand-in, so every lab runs offline, for free, and prints the same thing.
It is NOT intelligent: it follows a few hand-written rules about refunds and disputes. Set PAYGUARD_MODEL=openrouter
(and OPENROUTER_API_KEY) to put a real LLM in the same seat; the harness around it does not change."""
import json, os, re, urllib.request
from itertools import count


def call(name: str, **args) -> dict:
    return {"id": f"call_{next(_ids)}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


_ids = count(1)


def results(messages: list[dict], tool: str) -> list[str]:
    """Every result so far for one tool, read back out of the message list (the model's only memory)."""
    names = {c["id"]: c["function"]["name"] for m in messages for c in m.get("tool_calls") or []}
    return [m["content"] for m in messages if m["role"] == "tool" and names.get(m["tool_call_id"]) == tool]


class ScriptedModel:
    def complete(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        have = {t["function"]["name"] for t in tools or []}
        text = " ".join(m["content"] or "" for m in messages if m["role"] in ("user", "system"))
        ask = next(m["content"] for m in reversed(messages) if m["role"] == "user" and not m["content"].startswith("[Summary"))
        last = messages[-1]
        say = lambda t: {"role": "assistant", "content": t}
        do = lambda *calls: {"role": "assistant", "content": None, "tool_calls": list(calls)}
        pid = (re.search(r"pay_\d+", ask) or re.search(r"pay_\d+", text))
        pid = pid.group() if pid else None
        wants_dispute = bool(re.search(r"recogni[sz]e|fraud|dispute|not mine", ask, re.I))

        if not have:
            return say(f"I can't check {pid or 'that payment'}: I have no access to the payments system. I can only produce text.")
        if last["role"] == "tool" and last["content"].startswith(("ERROR", "DENIED", "REFUSED")):
            if "unknown tool" in last["content"]:
                return do(call("lookup_payment", payment_id=pid))
            return say(f"I could not complete that. The system said: {last['content']}")
        if "handoff" in have:                                   # a triage agent: classify, then hand off
            return do(call("handoff", to="disputes" if wants_dispute else "refunds", summary=ask[:120]))
        if re.search(r"duplicate|review all|every payment", ask, re.I):
            return self._duplicates(messages, text, say, do)
        if pid and not results(messages, "lookup_payment"):
            return do(call("lookup_payment", payment_id=pid))
        if wants_dispute and "open_dispute" in have:
            if not results(messages, "open_dispute"):
                return do(call("open_dispute", payment_id=pid, reason="customer does not recognise the charge"))
            return say(f"I opened a dispute on {pid}. {results(messages, 'open_dispute')[-1]}")
        if "issue_refund" in have:
            if "search_policy" in have and not results(messages, "search_policy"):
                return do(call("search_policy", topic="refund"))
            if not results(messages, "issue_refund"):
                amount = json.loads(results(messages, "lookup_payment")[-1])["amount"]
                if re.search(r"\bhalf\b", ask, re.I):
                    amount //= 2
                return do(call("issue_refund", payment_id=pid, amount=amount, reason="customer request"))
            return say(f"Done. {results(messages, 'issue_refund')[-1]}")
        if results(messages, "lookup_payment"):
            p = json.loads(results(messages, "lookup_payment")[-1])
            return say(f"{p['id']}: {p['merchant']}, ${p['amount'] / 100:.2f} on {p['day']}, status {p['status']}.")
        return say("I'm not sure how to help with that.")

    def _duplicates(self, messages, text, say, do):
        """A long task: list the customer's payments, look at each one, refund the later duplicate."""
        cus = re.search(r"cus_\d+", text).group()
        listed = results(messages, "list_payments")
        summary = next((m["content"] for m in messages if m["role"] == "user" and m["content"].startswith("[Summary")), "")
        if not listed and "payments:" not in summary:
            return do(call("list_payments", customer_id=cus))
        ids = re.findall(r"pay_\d+", listed[-1] if listed else summary.split("payments:")[1].split("\n")[0])
        seen = set(re.findall(r'"id": "(pay_\d+)"', " ".join(results(messages, "lookup_payment")))) | set(re.findall(r"checked (pay_\d+)", summary))
        todo = [i for i in ids if i not in seen]
        if todo:
            return do(call("lookup_payment", payment_id=todo[0]))
        if results(messages, "issue_refund"):
            return say(f"Reviewed {len(ids)} payments. {results(messages, 'issue_refund')[-1]}")
        rows = [dict(id=i, merchant=m, amount=int(a), day=d) for i, m, a, d in re.findall(r"checked (pay_\d+): (.+) (\d+) (\S+) \S+", summary)]
        rows += [json.loads(r) for r in results(messages, "lookup_payment") if r.startswith("{")]
        rows.sort(key=lambda p: p["id"])
        key = lambda p: (p["merchant"], p["amount"], p["day"])
        later = [p for i, p in enumerate(rows) if any(key(q) == key(p) for q in rows[:i])]
        if not later:
            return say(f"Reviewed {len(ids)} payments. No duplicates found.")
        return do(call("issue_refund", payment_id=later[0]["id"], amount=later[0]["amount"], reason="duplicate charge"))

    def summarize(self, old: list[dict]) -> str:
        """Compaction: terse minutes of the earlier work. Keeps ids, decisions and facts; drops raw dumps."""
        earlier = [m["content"].split("\n", 1)[1] for m in old if m["role"] == "user" and m["content"].startswith("[Summary")]
        lines = earlier[-1].split("\n") if earlier else []          # carry the previous minutes forward
        listed = results(old, "list_payments")
        if listed:
            lines.append("payments: " + " ".join(re.findall(r"pay_\d+", listed[-1])))
        lines += [f"checked {p['id']}: {p['merchant']} {p['amount']} {p['day']} {p['status']}"
                  for p in (json.loads(r) for r in results(old, "lookup_payment") if r.startswith("{"))]
        return "\n".join(lines) or "nothing of note yet"


class OpenRouterModel:
    """A real LLM through OpenRouter's HTTP API. Standard library only."""
    URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self):
        self.key = os.environ["OPENROUTER_API_KEY"]
        self.model = os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free")

    def complete(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        payload = {"model": self.model, "messages": messages, **({"tools": tools} if tools else {})}
        req = urllib.request.Request(self.URL, data=json.dumps(payload).encode(), method="POST",
                                     headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())["choices"][0]["message"]

    def summarize(self, old: list[dict]) -> str:
        prompt = "Summarize the earlier work as terse minutes. Keep ids, amounts, decisions and next steps.\n\n" + json.dumps(old)
        return self.complete([{"role": "user", "content": prompt}])["content"]


def get_model():
    return OpenRouterModel() if os.getenv("PAYGUARD_MODEL") == "openrouter" else ScriptedModel()
