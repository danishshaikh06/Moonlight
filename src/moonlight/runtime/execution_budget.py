"""Execution Budget

Controls how many resources an agent can consume during a run.

It enforces limits on:
Maximum execution steps.
Total input and output tokens.
Execution cost.
Total execution duration.
Consecutive repeated tool calls.

Before each model call or tool dispatch, the budget checks whether the operation is allowed and reserves the required resources.

Example: { "max_steps": 20, "max_tokens": 10000, "max_cost_units": 50000, "max_duration_ns": 60000000000, "max_consecutive_tool_calls": 3, "input_cost_per_token": 2, "output_cost_per_token": 5 }

Example: If a model request uses 30 input tokens and reserves 20 output tokens, the budget reserves 50 tokens in total.
The BudgetSnapshot tracks consumed reservations and the reason execution must stop, such as "tokens", "duration", or "repetition".
Reservations are irreversible, even if an admitted operation fails or is cancelled.
This module controls resource limits, not tool permissions or actual tool execution."""

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256
from typing import Literal

from moonlight.protocol.agent_decision import ToolDecision
from moonlight.runtime.execution_context import AgentExecutionContext

StopReason = Literal["duration", "steps", "tokens", "cost", "repetition"]


@dataclass(frozen=True, kw_only=True)
class BudgetLimits:
    """Run caps in steps, tokens, caller-defined cost units, and nanoseconds.

    Rates are expressed in the same cost units per token. The repetition cap
    counts consecutive admissions of the same tool name and arguments.
    """

    max_steps: int
    max_tokens: int
    max_cost_units: int
    max_duration_ns: int
    max_consecutive_tool_calls: int
    input_cost_per_token: int
    output_cost_per_token: int

    def __post_init__(self) -> None:
        limits = (
            (self.max_steps, 1),
            (self.max_tokens, 1),
            (self.max_cost_units, 1),
            (self.max_duration_ns, 1),
            (self.max_consecutive_tool_calls, 1),
            (self.input_cost_per_token, 0),
            (self.output_cost_per_token, 0),
        )
        for value, minimum in limits:
            if type(value) is not int:
                raise TypeError("Invalid budget limit")
            if value < minimum:
                raise ValueError("Invalid budget limit")


@dataclass(frozen=True, kw_only=True)
class BudgetSnapshot:
    """Cumulative reservations and the first denial, if any."""

    steps: int
    tokens: int
    cost_units: int
    consecutive_tool_calls: int
    stop_reason: StopReason | None


class ExecutionBudget:
    """Reserve capacity immediately before each model call or tool dispatch.

    One trusted, sequential, non-reentrant caller pairs admissions with the
    run's requests and parsed proposals. Proceed once only on None, enforce
    authorization separately, and abort on errors. Reservations are irreversible,
    including when an admitted call is abandoned, fails, or is cancelled.
    """

    def __init__(
        self,
        *,
        execution: AgentExecutionContext,
        limits: BudgetLimits,
        clock_ns: Callable[[], int] = time.monotonic_ns,
    ) -> None:
        if type(execution) is not AgentExecutionContext:
            raise TypeError("Expected AgentExecutionContext")
        if type(limits) is not BudgetLimits:
            raise TypeError("Expected BudgetLimits")
        if not callable(clock_ns):
            raise TypeError("Invalid budget clock")

        start_ns = clock_ns()
        if type(start_ns) is not int:
            raise TypeError("Invalid clock reading")

        self._limits = limits
        self._reserved_output_tokens = execution.reserved_output_tokens
        self._clock_ns = clock_ns
        self._start_ns = start_ns
        self._last_ns = start_ns
        self._tool_digest: bytes | None = None
        self._snapshot = BudgetSnapshot(
            steps=0, tokens=0, cost_units=0, consecutive_tool_calls=0, stop_reason=None
        )

    @property
    def snapshot(self) -> BudgetSnapshot:
        """Read cumulative reservations without sampling the clock."""
        return self._snapshot

    def admit_model(self, *, input_tokens: int) -> StopReason | None:
        """Charge one step, counted input, and the full bound output reserve.

        For input 30 and reserve 20 at respective rates 2 and 5, reserve 50
        tokens and 160 cost units. Pass the full request's count only after the
        builder returns successfully.
        """
        if self._snapshot.stop_reason is not None:
            return self._snapshot.stop_reason
        if type(input_tokens) is not int:
            raise TypeError("Invalid input tokens")
        if input_tokens <= 0:
            raise ValueError("Invalid input tokens")

        reserve = self._reserved_output_tokens
        return self._admit(
            tokens=input_tokens + reserve,
            cost_units=(
                input_tokens * self._limits.input_cost_per_token
                + reserve * self._limits.output_cost_per_token
            ),
            tool_digest=None,
        )

    def admit_tool(self, *, decision: ToolDecision) -> StopReason | None:
        """Charge one step for a parser-produced proposal and update the streak.

        Equal consecutive tool identities extend the streak across model calls.
        A different identity starts at one. Dispatch outcomes have no effect.
        """
        if self._snapshot.stop_reason is not None:
            return self._snapshot.stop_reason
        if type(decision) is not ToolDecision:
            raise TypeError("Expected ToolDecision")

        try:
            identity = json.dumps(
                [decision.name, decision.arguments],
                sort_keys=True,
                ensure_ascii=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("ascii")
        except (TypeError, ValueError, OverflowError, RecursionError):
            raise ValueError("Invalid tool identity") from None

        return self._admit(tokens=0, cost_units=0, tool_digest=sha256(identity).digest())

    def _admit(
        self, *, tokens: int, cost_units: int, tool_digest: bytes | None
    ) -> StopReason | None:
        now_ns = self._clock_ns()
        if type(now_ns) is not int:
            raise TypeError("Invalid clock reading")
        if now_ns < self._last_ns:
            raise ValueError("Invalid clock reading")

        current = self._snapshot
        streak = current.consecutive_tool_calls
        if tool_digest is not None:
            streak = streak + 1 if tool_digest == self._tool_digest else 1

        total_tokens = current.tokens + tokens
        total_cost = current.cost_units + cost_units
        reason = self._stop_reason(
            elapsed_ns=now_ns - self._start_ns,
            total_tokens=total_tokens,
            total_cost=total_cost,
            streak=streak,
        )
        if reason is not None:
            self._snapshot = replace(current, stop_reason=reason)
            return reason

        self._snapshot = BudgetSnapshot(
            steps=current.steps + 1,
            tokens=total_tokens,
            cost_units=total_cost,
            consecutive_tool_calls=streak,
            stop_reason=None,
        )
        self._last_ns = now_ns
        if tool_digest is not None:
            self._tool_digest = tool_digest
        return None

    def _stop_reason(
        self, *, elapsed_ns: int, total_tokens: int, total_cost: int, streak: int
    ) -> StopReason | None:
        """Return the first exhausted limit, allowing a charge to fit exactly."""
        current = self._snapshot
        limits = self._limits
        if elapsed_ns >= limits.max_duration_ns:
            return "duration"
        if current.steps >= limits.max_steps:
            return "steps"
        if current.tokens >= limits.max_tokens or total_tokens > limits.max_tokens:
            return "tokens"
        if current.cost_units >= limits.max_cost_units or total_cost > limits.max_cost_units:
            return "cost"
        if streak > limits.max_consecutive_tool_calls:
            return "repetition"
        return None
