"""Two independent defences between a model's request and the real world.

  model requests an action
          |
  case scope: is it inside this case?          (the sandbox)
          |
  permission gate: ALLOW / ASK / DENY          (the policy)
          |
  execute only if both permit it

The model never approves itself. A refusal goes back into the loop as a tool result the model can read."""
from enum import Enum
from typing import Callable

from .ledger import Ledger, money
from .tools import Tool, execute_tool


class Decision(str, Enum):
    ALLOW = "allow"
    ASK = "ask"
    DENY = "deny"


class CaseScope:
    """The sandbox for a support agent: a case is bound to ONE customer. Nothing else is reachable."""

    def __init__(self, ledger: Ledger, customer: str):
        self.ledger, self.customer = ledger, customer

    def violation(self, tool: Tool, args: dict) -> str | None:
        if "customer_id" in args and args["customer_id"] != self.customer:
            return f"customer {args['customer_id']} is outside this case ({self.customer})"
        payment = self.ledger.payment(args.get("payment_id", ""))
        if payment and payment["customer"] != self.customer:
            return f"payment {payment['id']} belongs to another customer; outside this case ({self.customer})"
        return None


class PermissionGate:
    """strict: ask before every write.  normal: small refunds pass, larger ones ask.  auto: no asking.
    In every mode, money above the hard cap is denied."""

    def __init__(self, mode: str = "normal", auto_limit: int = 5000, hard_cap: int = 50000):
        self.mode, self.auto_limit, self.hard_cap = mode, auto_limit, hard_cap

    def decide(self, tool: Tool, args: dict) -> tuple[Decision, str]:
        if not tool.writes:
            return Decision.ALLOW, "read-only"
        amount = args.get("amount", 0)
        if amount > self.hard_cap:
            return Decision.DENY, f"{money(amount)} is above the hard cap of {money(self.hard_cap)}"
        if self.mode == "auto":
            return Decision.ALLOW, "auto mode"
        if self.mode == "strict":
            return Decision.ASK, "strict mode asks before every write"
        if tool.name == "issue_refund" and amount > self.auto_limit:
            return Decision.ASK, f"refunds over {money(self.auto_limit)} need a human"
        return Decision.ALLOW, "within the automatic limit"


class SafeExecutor:
    """Wraps tool execution. Use it as the loop's `execute` function."""

    def __init__(self, tools: dict[str, Tool], scope: CaseScope, gate: PermissionGate,
                 approver: Callable[[str, dict, str], bool], log: Callable = print):
        self.tools, self.scope, self.gate, self.approver, self.log = tools, scope, gate, approver, log

    def __call__(self, name: str, args: dict, **hidden) -> str:
        tool = self.tools.get(name)
        if tool is None or not isinstance(args, dict):
            return execute_tool(self.tools, name, args)            # let the contract layer explain the error
        problem = self.scope.violation(tool, args)
        if problem:
            self.log(f"        scope: DENY  ({problem})")
            return f"DENIED by case scope: {problem}"
        decision, reason = self.gate.decide(tool, args)
        self.log(f"        gate:  {decision.name}  ({reason})")
        if decision is Decision.DENY:
            return f"DENIED by policy: {reason}"
        if decision is Decision.ASK and not self.approver(name, args, reason):
            return f"REFUSED: a human agent declined this action ({reason})"
        return execute_tool(self.tools, name, args, **hidden)
