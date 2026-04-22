from math import isqrt
from runtime_callable import runtime_only, time_usage, memory_usage


@runtime_only
@time_usage
@memory_usage
def is_prime_def(num: int) -> bool:
    """
    Check if a number is prime using a normal function.

    Logic:
    - Numbers less than or equal to 1 are not prime.
    - Check divisibility from 2 up to the integer square root.
    - If no divisor is found, the number is prime.
    """
    return num > 1 and all(num % i != 0 for i in range(2, isqrt(num) + 1))


# lambda version
is_prime_lambda = lambda num: num > 1 and all(
    num % i != 0 for i in range(2, isqrt(num) + 1)
)

# Rename lambda for cleaner decorator output
is_prime_lambda.__name__ = "is_prime_lambda"

# Apply decorators manually because lambda cannot use @decorator syntax
is_prime_lambda = runtime_only(time_usage(memory_usage(is_prime_lambda)))


def main() -> None:
    """
    Demonstrate decorator usage on both normal and lambda functions.
    """
    print("Using normal def function")
    print(is_prime_def(29))
    print(is_prime_def(100))

    print()
    print("Using lambda function")
    print(is_prime_lambda(29))
    print(is_prime_lambda(100))


if __name__ == "__main__":
    main()
