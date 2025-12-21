"""
Async runner for non-blocking GUI operations.

Uses threading to prevent the UI from freezing during long operations.
"""

import threading
from typing import Callable, Any


class AsyncRunner:
    """
    Helper class for running tasks asynchronously in GUI applications.

    Prevents UI freezing by running long operations in background threads.
    """

    def run_async(
        self,
        task: Callable[[], Any],
        on_complete: Callable[[Any], None] = None,
        on_error: Callable[[Exception], None] = None
    ):
        """
        Run a task asynchronously.

        Args:
            task: Function to run in background thread
            on_complete: Callback when task completes successfully (receives result)
            on_error: Callback when task raises exception (receives exception)
        """
        def worker():
            try:
                result = task()
                if on_complete:
                    on_complete(result)
            except Exception as e:
                if on_error:
                    on_error(e)
                else:
                    raise

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
