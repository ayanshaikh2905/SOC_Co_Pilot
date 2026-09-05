"""
utils/helpers.py
-----------------
General utility functions for async execution, formatting, and safety.
"""

import asyncio
import concurrent.futures
import logging
from typing import Any, Coroutine

logger = logging.getLogger(__name__)


def run_async_safely(coro: Coroutine) -> Any:
    """
    Safely execute an async coroutine from synchronous code,
    even if an event loop is already running in the current thread.
    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        # Running inside an existing event loop thread -> run in new thread executor
        with concurrent.futures.ThreadPoolExecutor() as pool:
            future = pool.submit(asyncio.run, coro)
            return future.result()
    else:
        return asyncio.run(coro)
