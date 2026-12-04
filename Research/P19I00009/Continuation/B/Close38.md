# Whole second cell `(f,h)=(12,38)`

The proof applies to `19^30·T^12·130027^38` at `N ≤ 10^2400`. It uses the frozen historical tree with hash `3ef2bb09e8cfdbc8151dbaa1648f7b04a6ff3d739535741ca2870feae5be81aa`. The historical tree closed 27,895 leaves and exported 22 live prefixes. No historical files were modified.

Run these checkers in order with assertions enabled, using `python -I -S -B -X int_max_str_digits=0`:

1. [Part38.py](Part38.py) `--check`: cold-replay the historical ancestry, validate the frozen export byte-for-byte after newline normalization, and check the old row 45366 plus nine new joint-price cuts. Exactly 12 rows remain.
2. [Part38More.py](Part38More.py) `--check`: close nine more rows, leaving 45627, 45640 and 45642. Some rows use candidate divisors from the [historical size packet](../../E/H38Sizes.json); each used label is independently checked for primality and actual divisibility.
3. [Part38R45642.py](Part38R45642.py) `--check`: check four live output valuations jointly to close 45640 and 45642. Only row 45627 remains.
4. [Close38.py](Close38.py) `--check`: check the exact compulsory heights `[2,4,6,8,10,12,14,16]` of `214235969289761221171` on row 45627, then verify that the exclusions partition all 22 original live prefixes.

The last height 2 uses the independently verified complete factorization of `σ(214235969289761221171²)`. Its largest prime is authenticated by the [offline ECPP fixture](H38LastPrimes.json). With this demand accounted for, the exact free, named and interior roles are empty and all carrier windows are exhausted; the main carrier block contributes 147,196 projected pairs and 27,170 CRT checks. Heights 4, 8, 12 and 14 exceed abundancy 2; the other three heights have zero surviving roles and carrier pairs. Historical `ban` lines are not needed by these analytic cuts: each exact prefix is excluded even when its bans are dropped.

The resulting scope is exactly `(12,38)`, not the entire `f=12` domain.
