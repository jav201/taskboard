"""Simulate Windows' Pilot.pause(): `wait_for_idle` decides "idle" by comparing
process_time() with wall time; on Windows process_time() ticks in ~15.6 ms steps,
so a 20 ms window that did <15.6 ms of CPU reads 0 CPU and passes as idle at the
FIRST window. Here: one SLEEP_GRANULARITY window, then idle."""
import asyncio
import textual.pilot as _pilot
from textual._wait import SLEEP_GRANULARITY


async def _first_window_idle(min_sleep=SLEEP_GRANULARITY, max_sleep=1):
    await asyncio.sleep(SLEEP_GRANULARITY)


_pilot.wait_for_idle = _first_window_idle
