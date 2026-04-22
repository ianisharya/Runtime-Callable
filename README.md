# Runtime-Callable

Utility module for cross-cutting concerns. It provides decorators that can be applied across functions.

## This guide shows how to use the decorators (`runtime_only`, `time_usage`, and `memory_usage`) from `runtime_callable.py` on an `is_prime` function in two forms:

1. A normal `def` function
2. A lambda function

It also explains an important limitation:

- `@decorator` syntax works with functions defined using `def`
- A lambda cannot use `@decorator` syntax directly
- For a lambda, decorators must be applied by reassignment

## Prerequisites

Make sure your `runtime_callable.py` contains these decorators:

- `runtime_only`
- `time_usage`
- `memory_usage`

Example import:

```python
from runtime_callable import runtime_only, time_usage, memory_usage
from math import isqrt
```

## 1. Usage with a normal `def` function

This is the cleanest form when you want to use decorator syntax directly.

```python
from math import isqrt
from runtime_callable import runtime_only, time_usage, memory_usage


@runtime_only
@time_usage
@memory_usage
def is_prime(num: int) -> bool:
    return num > 1 and all(
        num % i != 0 for i in range(2, isqrt(num) + 1)
    )


print(is_prime(999983))
print(is_prime(1000000))
```

### Logic

Decorator application happens from bottom to top.

So this:

```python
@runtime_only
@time_usage
@memory_usage
def is_prime(...):
    ...
```

is equivalent to:

```python
is_prime = runtime_only(time_usage(memory_usage(is_prime)))
```

That means:

1. `memory_usage` wraps `is_prime`
2. `time_usage` wraps the result
3. `runtime_only` wraps the result again

## 2. Usage with a lambda function

A lambda cannot be decorated with `@` syntax directly.

This will **not** work:

```python
@runtime_only
@time_usage
@memory_usage
is_prime = lambda num: num > 1 and all(
    num % i != 0 for i in range(2, isqrt(num) + 1)
)
```

The correct way is to define the lambda first, then wrap it manually.

```python
from math import isqrt
from runtime_callable import runtime_only, time_usage, memory_usage


is_prime = lambda num: num > 1 and all(
    num % i != 0 for i in range(2, isqrt(num) + 1)
)

# Optional but recommended.
# This makes logs display "is_prime" instead of "<lambda>".
is_prime.__name__ = "is_prime"

is_prime = runtime_only(time_usage(memory_usage(is_prime)))

print(is_prime(999983))
print(is_prime(1000000))
```

## 3. Why lambda needs reassignment

Decorator syntax in Python only applies to `def` and `class` blocks.

So for a lambda, this is the correct mental model:

```python
is_prime = lambda num: ...
is_prime = runtime_only(time_usage(memory_usage(is_prime)))
```

This gives you the same final effect as stacked decorators on a normal function.

## 4. Example `is_prime` logic

Both versions above use this prime check:

```python
num > 1 and all(num % i != 0 for i in range(2, isqrt(num) + 1))
```

### Why this works

- A number less than or equal to 1 is not prime
- A number is prime if no integer from `2` to `sqrt(num)` divides it evenly
- `isqrt(num)` gives the integer square root safely without floating point issues

## 5. Example output

Your exact timing and memory values will vary, but output will look like this:

```text
Runtime call: "is_prime"
Peak memory for "is_prime": 312 bytes (0.30 KiB)
Time usage for "is_prime": 0.012341 seconds
True

Runtime call: "is_prime"
Peak memory for "is_prime": 312 bytes (0.30 KiB)
Time usage for "is_prime": 0.000004 seconds
False
```

## 6. Full example for normal `def`

```python
from math import isqrt
from runtime_callable import runtime_only, time_usage, memory_usage


@runtime_only
@time_usage
@memory_usage
def is_prime(num: int) -> bool:
    return num > 1 and all(
        num % i != 0 for i in range(2, isqrt(num) + 1)
    )


print(is_prime(29))
print(is_prime(100))
```

## 7. Full example for lambda

```python
from math import isqrt
from runtime_callable import runtime_only, time_usage, memory_usage


is_prime = lambda num: num > 1 and all(
    num % i != 0 for i in range(2, isqrt(num) + 1)
)

is_prime.__name__ = "is_prime"
is_prime = runtime_only(time_usage(memory_usage(is_prime)))

print(is_prime(29))
print(is_prime(100))
```

## 8. Best practice note

If readability matters, prefer the normal `def` version.

Use the lambda version only when you specifically want a lambda-based callable and are comfortable applying decorators through reassignment.

## 9. Summary

- Use `@runtime_only`, `@time_usage`, and `@memory_usage` directly on normal functions
- For lambdas, wrap the function manually using reassignment
- Setting `__name__` on the lambda improves logging output
- The decorated `is_prime` works the same way in both cases
