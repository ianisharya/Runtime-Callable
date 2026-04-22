"""
Utility module for cross-cutting concerns.

Provides decorators that can be applied across functions.
"""

import functools
import time
import tracemalloc
from typing import Callable, TypeVar, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")


def _callable_name(func: Callable[P, R]) -> str:
    """
    Return a readable callable name for logging.
    """
    return getattr(func, "__name__", func.__class__.__name__)


def runtime_only(func: Callable[P, R]) -> Callable[P, R]:
    """
    Decorator that adds runtime logging before a function executes.

    Logic:
    - Accept any function `func`.
    - Return a wrapper function with the same signature.
    - Before calling the real function, print its name.
    - Then execute and return the original function result.

    This is useful for debugging and tracing program flow.
    """

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f'Runtime call: "{_callable_name(func)}"')
        return func(*args, **kwargs)

    return wrapper


def time_usage(func: Callable[P, R]) -> Callable[P, R]:
    """
    Decorator that measures execution time of a function call.

    Logic:
    - Record start time just before the function runs.
    - Execute the function.
    - Record end time after execution completes.
    - Print elapsed time.
    - Return the original result unchanged.
    """

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start_time = time.perf_counter()

        try:
            return func(*args, **kwargs)
        finally:
            elapsed_time = time.perf_counter() - start_time
            print(
                f'Time usage for "{_callable_name(func)}": '
                f"{elapsed_time:.6f} seconds"
            )

    return wrapper


def memory_usage(func: Callable[P, R]) -> Callable[P, R]:
    """
    Decorator that measures peak memory usage of a function call.

    Logic:
    - Start tracemalloc before the function runs.
    - Execute the function.
    - Read current and peak traced memory.
    - Print peak memory used during tracing.
    - Return the original result unchanged.

    Notes:
    - Peak memory is reported in bytes and KiB.
    - This measures Python-traced memory, not total process memory.
    """

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        was_tracing = tracemalloc.is_tracing()

        if not was_tracing:
            tracemalloc.start()
        else:
            tracemalloc.reset_peak()

        try:
            return func(*args, **kwargs)
        finally:
            _, peak = tracemalloc.get_traced_memory()
            print(
                f'Peak memory for "{_callable_name(func)}": '
                f"{peak} bytes ({peak / 1024:.2f} KiB)"
            )

            if not was_tracing:
                tracemalloc.stop()

    return wrapper


# end of file
