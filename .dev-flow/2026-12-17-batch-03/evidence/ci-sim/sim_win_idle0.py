"""Harsher Windows pause: the idle check passes with no wall-clock window at all
(asyncio.sleep(0)) — only the message ordering `_wait_for_screen` guarantees remains."""
import asyncio
import textual.pilot as _pilot


async def _no_window_idle(min_sleep=0, max_sleep=1):
    await asyncio.sleep(0)


_pilot.wait_for_idle = _no_window_idle
