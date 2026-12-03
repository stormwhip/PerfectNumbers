# Direct exact abundance contradiction at the h6 anchor 2, pivot height 1

This proof uses only `19^30,T²,S⁶,43534329360652033²,719850697¹` (the exponent of `S=1517447…79977` is **6**). The last assigned prime is the Euler prime, so every further forced prime has positive **even** height. Do not import any bans from the other canonical key.

The fixed output has `v₃=2`. Its prime divisors include `3,7,13,43,139,369913,181,499,15901,38167,38239,418699`, all distinct from the five fixed rows. The [cold checker](H6Seven.py) recomputes each prime and its divisibility; no completeness assumption on any factorization is needed. Give every forced prime exponent two. Increasing *either* 3 or 7 to height four makes the product of their exact `σ(p^a)/p^a` and those of the five fixed rows **strictly greater than two**. Each factor increases with exponent. Hence `v₃(N)=v₇(N)=2`. But `σ(7²)=57` contributes a third 3 on top of the two fixed ones, impossible.

The [parent-fiber lemma](H6LocalBans.py) separately proves `5∤N` throughout this **particular** f2.h6 fiber, and shows `7|N` implies `3²∥N` there, even with no fixed Euler. It minimizes over all possible Euler locations, giving back the possible first power of at most one of the forced primes.
