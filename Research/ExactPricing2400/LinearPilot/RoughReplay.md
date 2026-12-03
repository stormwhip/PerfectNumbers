# Exact accelerated rough-block scan

The optional [C++17 scanner](RoughProgression.cpp) agrees with the original [Python segmented progression](OddCompletion.py) on the two odd-factor intervals at `Q=5·10^574`. A full replay using the new scanner and the [frozen CRT join](../../Dec02Frontier2400/FastJoinDouble31.cpp) matched every field of the [strict cutoff receipt](Budget75Q5e574.json), including 146,294,601 and 92,181,186 prime trial divisions. The default Python progression remains unchanged and can be selected without `--fast-rough`. The hybrid replay took 519 s on the research host.

The scanner runs over `k` for which `lo≤1+2ℓk≤hi`. It first computes the exact integer square root of `hi`, then enumerates every odd trial prime up to it by Eratosthenes. Primes dividing `2ℓ` never divide the progression; each other prime eliminates exactly one index residue, computed by the Euclidean algorithm. Because `lo>√hi`, eliminating a multiple cannot inadvertently eliminate the prime itself. A candidate `q=1+2ℓk` that remains after all sieving is prime. The 128-bit accumulator divides exact little-endian 64-bit limbs of the decimal input by `q`; it carries a single exact remainder from each limb to the next. A divisor returns nonzero exit, so it cannot be mistaken for a valid zero-hit count. The wrapper requires a complete count transcript, checks its integer domain against the progression length, and rejects nonzero or incomplete runs.

Besides the two full-sized source scans, 32 seeded finite progressions agreed exactly against the Python implementation. A synthetic control places the actually prime divisor 100000000567 in the interval `[100000000566,100000000568]` with ℓ=269: input 100000000567 gives exit 3 and the real divisor, while input 100000000569 gives `COMPLETE 1`. Only completed bounded enumerations certify anything. No prime-power or global factorization is inferred.

```sh
g++ -O3 -std=c++17 Research/Dec02Frontier2400/FastJoinDouble31.cpp -o /tmp/pricing-linear-join
g++ -O3 -std=c++17 Research/ExactPricing2400/LinearPilot/RoughProgression.cpp -o /tmp/pricing-rough
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/OddCompletion.py --fast /tmp/pricing-linear-join --fast-rough /tmp/pricing-rough --factor 5 --exponent 574 --compare Research/ExactPricing2400/LinearPilot/Budget75Q5e574.json
```