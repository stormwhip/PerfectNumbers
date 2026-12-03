from math import isqrt, prod


def primes_through(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            for multiple in range(p * p, limit + 1, p):
                sieve[multiple] = 0
    return [p for p, is_prime in enumerate(sieve) if is_prime]


def main():
    size_limit = 10**2400
    primes = primes_through(4000)
    excluded = [p for p in primes if 5 <= p < 421]
    tail = [p for p in primes if p >= 421][:377]
    if len(excluded) != 79 or len(tail) != 377:
        raise ValueError("Unexpected prime count")

    minimum_size = 3**4 * tail[0] * prod(p**2 for p in tail[1:])
    if minimum_size <= size_limit:
        raise ValueError("The 377-prime size comparison failed")

    abundance_primes = tail[:-1]
    if 3 * prod(abundance_primes) >= 4 * prod(p - 1 for p in abundance_primes):
        raise ValueError("The 376-prime abundancy comparison failed")

    if 3**6000 <= size_limit or 6000 > 23_000_000_000:
        raise ValueError("The literature exponent does not clear the size limit")

    if 13 ** (2 * 3**7 - 1) <= size_limit:
        raise ValueError("The Euler LTE size comparison failed")

    print("PASS: conditional cutoff at 421, literature size threshold, Euler LTE cap")


if __name__ == "__main__":
    main()
