"""LAB 13 - Shared services: one platform, many client banks. Quotas, metering, and an isolation test that runs in CI."""
from collections import defaultdict
from common import *


class TenantStore:
    """Tenant scope is enforced in the data layer. No prompt and no caller can widen it."""
    def __init__(self, payments):
        self._rows = payments

    def for_tenant(self, tenant: str):
        return [p for p in self._rows if p.tenant == tenant]

    def get(self, tenant: str, msg_id: str):
        p = next((p for p in self._rows if p.msg_id == msg_id), None)
        if p and p.tenant != tenant:
            raise PermissionError(f"{msg_id} is not visible to {tenant}")
        return p


class Quota:
    def __init__(self, per_minute: dict):
        self.limit, self.used = per_minute, defaultdict(int)

    def take(self, tenant: str) -> bool:
        if self.used[tenant] >= self.limit[tenant]:
            return False
        self.used[tenant] += 1
        return True


store, quota = TenantStore(EXCEPTIONS), Quota({"bank-a": 6, "bank-b": 6})
meter = defaultdict(lambda: {"cases": 0, "tokens": 0, "throttled": 0})
model = MockModel("payments-slm", 0.9, 0.0002, 80)

banner("a noisy neighbour: bank-a floods the queue")
work = [("bank-a", p) for p in store.for_tenant("bank-a")] + [("bank-b", p) for p in store.for_tenant("bank-b")]
for tenant, p in work:
    if not quota.take(tenant):
        meter[tenant]["throttled"] += 1
        continue
    before = model.tokens
    model.classify(p)
    meter[tenant]["cases"] += 1; meter[tenant]["tokens"] += model.tokens - before
for tenant, m in meter.items():
    print(f"{tenant}: processed {m['cases']}, throttled {m['throttled']}, tokens {m['tokens']}, cost ${m['tokens'] / 1000 * model.cost_per_1k:.5f}")
print("bank-b was fully served although bank-a hit its limit:", meter["bank-b"]["throttled"] == 0)

banner("isolation tests (these run in CI, on every change)")
tests = {
    "bank-b lists only its own payments": all(p.tenant == "bank-b" for p in store.for_tenant("bank-b")),
    "bank-b cannot fetch a bank-a payment by id": False,
    "usage is metered per tenant": set(meter) == {"bank-a", "bank-b"},
}
try:
    store.get("bank-b", "P-1003")
except PermissionError as e:
    tests["bank-b cannot fetch a bank-a payment by id"] = True
    print("  attempt:", e)
for name, ok in tests.items():
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
