"""{{DUT}} cocotb reusable testbench architecture.

This module should contain only reusable infrastructure and high-level helper
APIs. Concrete business assertions for FG/FC/CK belong in `test_*.py`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Deque, Dict, List, Optional
from collections import deque

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer

from {{DUT}}_function_coverage_def import {{DUT}}CoverageModel


HIGH_LEVEL_HELPER_APIS = (
    "api_{{DUT}}_reset",
    "api_{{DUT}}_cycle",
    "api_{{DUT}}_sample",
)


TEST_CASE_OWNERSHIP = (
    "Coverage sampling strategy for FG/FC/CK",
    "Business assertions and failure messages",
    "Scenario-specific stimulus sequence and corner cases",
)


@dataclass(frozen=True)
class {{DUT}}Sample:
    """One sampled DUT observation."""

    cycle: int
    values: Dict[str, int]


class {{DUT}}Driver:
    """Drive DUT inputs. Extend this class based on real port names."""

    def __init__(self, dut) -> None:
        self.dut = dut

    def init_inputs(self) -> None:
        """Initialize all known inputs to safe defaults."""
        # Example:
        # self.dut.rst_n.value = 1
        # self.dut.enable.value = 0
        pass


class {{DUT}}Monitor:
    """Sample DUT outputs or visible interface state."""

    def __init__(self, dut) -> None:
        self.dut = dut
        self.history: List[{{DUT}}Sample] = []

    def sample(self, cycle: int, observed: Optional[Dict[str, int]] = None) -> {{DUT}}Sample:
        item = {{DUT}}Sample(cycle=cycle, values=observed or {})
        self.history.append(item)
        return item

    def latest(self) -> Optional[{{DUT}}Sample]:
        return self.history[-1] if self.history else None


class {{DUT}}Scoreboard:
    """Generic scoreboard scaffold with extension points."""

    def __init__(self) -> None:
        self.expected: Deque[Any] = deque()
        self.observed: Deque[Any] = deque()
        self.mismatches: List[Dict[str, Any]] = []

    def push_expected(self, item: Any) -> None:
        self.expected.append(item)

    def push_observed(self, item: Any) -> None:
        self.observed.append(item)

    def compare_next(self, comparator: Optional[Callable[[Any, Any], bool]] = None) -> Optional[bool]:
        if not self.expected or not self.observed:
            return None
        exp = self.expected.popleft()
        obs = self.observed.popleft()
        matched = comparator(exp, obs) if comparator else (exp == obs)
        if not matched:
            self.mismatches.append({"expected": exp, "observed": obs})
        return matched


class {{DUT}}Env:
    """Top-level environment: context, timing helpers, driver, monitor, scoreboard."""

    def __init__(
        self,
        dut,
        *,
        clk_name: str = "clk",
        clock_period_ns: int = 10,
        autostart_clock: bool = True,
    ) -> None:
        self.dut = dut
        self.clock_period_ns = clock_period_ns
        self.cycle = 0
        self.clk = getattr(dut, clk_name, None)
        self.has_clock = self.clk is not None

        self.driver = {{DUT}}Driver(dut)
        self.monitor = {{DUT}}Monitor(dut)
        self.scoreboard = {{DUT}}Scoreboard()
        self.coverage = {{DUT}}CoverageModel()

        self.driver.init_inputs()
        if autostart_clock and self.has_clock:
            self.start_clock()

    def start_clock(self) -> None:
        if self.has_clock:
            cocotb.start_soon(Clock(self.clk, self.clock_period_ns, units="ns").start())

    async def wait_cycle(self, cycles: int = 1) -> None:
        if cycles < 0:
            raise ValueError(f"cycles must be >= 0, got {cycles}")
        if self.has_clock:
            for _ in range(cycles):
                await RisingEdge(self.clk)
                self.cycle += 1
        else:
            await self.wait_time_ns(max(1, cycles) * self.clock_period_ns)

    async def wait_fall(self, cycles: int = 1) -> None:
        if not self.has_clock:
            raise RuntimeError("wait_fall requires a clock signal")
        for _ in range(cycles):
            await FallingEdge(self.clk)

    async def wait_time_ns(self, time_ns: int) -> None:
        if time_ns < 0:
            raise ValueError(f"time_ns must be >= 0, got {time_ns}")
        if time_ns:
            await Timer(time_ns, units="ns")

    async def settle(self, settle_ns: int = 1) -> None:
        await self.wait_time_ns(settle_ns)

    def sample(self, observed: Optional[Dict[str, int]] = None) -> {{DUT}}Sample:
        return self.monitor.sample(cycle=self.cycle, observed=observed)

    async def reset(self, hold_cycles: int = 2, release_cycles: int = 1) -> {{DUT}}Sample:
        """Extend this helper based on actual reset style and signal names."""
        # Example:
        # self.dut.rst_n.value = 0
        # await self.wait_cycle(hold_cycles)
        # self.dut.rst_n.value = 1
        # await self.wait_cycle(release_cycles)
        if self.has_clock:
            await self.wait_cycle(max(1, hold_cycles + release_cycles))
        else:
            await self.settle()
        return self.sample()


def make_env(
    dut,
    *,
    clk_name: str = "clk",
    clock_period_ns: int = 10,
    autostart_clock: bool = True,
) -> {{DUT}}Env:
    """Factory for consistent environment construction in test files."""

    return {{DUT}}Env(
        dut,
        clk_name=clk_name,
        clock_period_ns=clock_period_ns,
        autostart_clock=autostart_clock,
    )


async def api_{{DUT}}_reset(env: {{DUT}}Env, hold_cycles: int = 2, release_cycles: int = 1) -> {{DUT}}Sample:
    """High-level helper: perform reset and return a sampled state."""

    return await env.reset(hold_cycles=hold_cycles, release_cycles=release_cycles)


async def api_{{DUT}}_cycle(env: {{DUT}}Env, cycles: int = 1) -> {{DUT}}Sample:
    """High-level helper: advance simulation cycles and sample once."""

    await env.wait_cycle(cycles)
    return env.sample()


async def api_{{DUT}}_sample(env: {{DUT}}Env, settle_ns: int = 0) -> {{DUT}}Sample:
    """High-level helper: sample the current visible DUT state."""

    if settle_ns:
        await env.settle(settle_ns)
    return env.sample()


__all__ = [
    "{{DUT}}Sample",
    "HIGH_LEVEL_HELPER_APIS",
    "TEST_CASE_OWNERSHIP",
    "{{DUT}}Driver",
    "{{DUT}}Monitor",
    "{{DUT}}Scoreboard",
    "{{DUT}}Env",
    "make_env",
    "api_{{DUT}}_reset",
    "api_{{DUT}}_cycle",
    "api_{{DUT}}_sample",
]
