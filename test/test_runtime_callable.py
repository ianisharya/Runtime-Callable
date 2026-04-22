import re
from math import isqrt

import pytest

from runtime_callable import runtime_only, time_usage, memory_usage


def test_runtime_only_returns_original_result(capsys):
    @runtime_only
    def add(a: int, b: int) -> int:
        return a + b

    result = add(2, 3)

    captured = capsys.readouterr()

    assert result == 5
    assert 'Runtime call: "add"' in captured.out


def test_time_usage_returns_original_result_and_prints_time(capsys):
    @time_usage
    def multiply(a: int, b: int) -> int:
        return a * b

    result = multiply(4, 5)

    captured = capsys.readouterr()

    assert result == 20
    assert 'Time usage for "multiply":' in captured.out
    assert "seconds" in captured.out


def test_memory_usage_returns_original_result_and_prints_peak_memory(capsys):
    @memory_usage
    def build_list(n: int) -> list[int]:
        return list(range(n))

    result = build_list(1000)

    captured = capsys.readouterr()

    assert result == list(range(1000))
    assert 'Peak memory for "build_list":' in captured.out
    assert "bytes" in captured.out
    assert "KiB" in captured.out


def test_stacked_decorators_work_together(capsys):
    @runtime_only
    @time_usage
    @memory_usage
    def subtract(a: int, b: int) -> int:
        return a - b

    result = subtract(10, 4)

    captured = capsys.readouterr()

    assert result == 6
    assert 'Runtime call: "subtract"' in captured.out
    assert 'Time usage for "subtract":' in captured.out
    assert 'Peak memory for "subtract":' in captured.out


def test_lambda_can_be_wrapped_by_reassignment(capsys):
    is_prime = lambda num: num > 1 and all(
        num % i != 0 for i in range(2, isqrt(num) + 1)
    )
    is_prime.__name__ = "is_prime"

    is_prime = runtime_only(time_usage(memory_usage(is_prime)))

    result_prime = is_prime(29)
    result_non_prime = is_prime(100)

    captured = capsys.readouterr()

    assert result_prime is True
    assert result_non_prime is False
    assert 'Runtime call: "is_prime"' in captured.out
    assert 'Time usage for "is_prime":' in captured.out
    assert 'Peak memory for "is_prime":' in captured.out


def test_wraps_preserves_function_metadata():
    @runtime_only
    def sample_function() -> str:
        """Example docstring."""
        return "ok"

    assert sample_function.__name__ == "sample_function"
    assert sample_function.__doc__ == "Example docstring."


def test_time_usage_print_format_contains_numeric_seconds(capsys):
    @time_usage
    def noop() -> None:
        return None

    noop()

    captured = capsys.readouterr()

    assert re.search(
        r'Time usage for "noop": \d+\.\d{6} seconds',
        captured.out,
    )


def test_memory_usage_print_format_contains_numeric_bytes_and_kib(capsys):
    @memory_usage
    def allocate() -> list[int]:
        return [1, 2, 3, 4, 5]

    allocate()

    captured = capsys.readouterr()

    assert re.search(
        r'Peak memory for "allocate": \d+ bytes \(\d+\.\d{2} KiB\)',
        captured.out,
    )


def test_runtime_only_propagates_exceptions(capsys):
    @runtime_only
    def explode() -> None:
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        explode()

    captured = capsys.readouterr()
    assert 'Runtime call: "explode"' in captured.out


def test_time_usage_propagates_exceptions_and_still_logs(capsys):
    @time_usage
    def explode() -> None:
        raise RuntimeError("failure")

    with pytest.raises(RuntimeError, match="failure"):
        explode()

    captured = capsys.readouterr()
    assert 'Time usage for "explode":' in captured.out


def test_memory_usage_propagates_exceptions_and_still_logs(capsys):
    @memory_usage
    def explode() -> None:
        raise RuntimeError("failure")

    with pytest.raises(RuntimeError, match="failure"):
        explode()

    captured = capsys.readouterr()
    assert 'Peak memory for "explode":' in captured.out
