"""Per-request phase timings for Server-Timing."""

from __future__ import annotations

import time
from contextvars import ContextVar

_phases: ContextVar[dict[str, float] | None] = ContextVar("request_phases", default=None)


def start_request_timing() -> None:
    _phases.set({})


def add_timing(name: str, seconds: float) -> None:
    phases = _phases.get()
    if phases is None:
        return
    phases[name] = phases.get(name, 0.0) + seconds


def server_timing_header() -> str:
    phases = _phases.get() or {}
    return ", ".join(f"{name};dur={value * 1000:.1f}" for name, value in phases.items())


class timed:
    def __init__(self, name: str) -> None:
        self.name = name
        self.started = 0.0

    def __enter__(self) -> None:
        self.started = time.perf_counter()

    def __exit__(self, *_exc: object) -> None:
        add_timing(self.name, time.perf_counter() - self.started)
