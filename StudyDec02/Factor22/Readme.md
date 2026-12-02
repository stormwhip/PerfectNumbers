# Factor attempt: `(11,18): f=30, k=22`

Set `a=3349427` and `C=(a^23−1)/((a−1)·461)`. Division is exact; C is the 141-digit integer `768511862735678060087174490283564642314645772963566771989105959608015444093278436676132234360069636510415448331202645645178674921537730655337`. It fails the base-2 Fermat test, so is **composite**. This is not a primality certificate for *any* new factor. The on-host checkfacts index for `(3349427,23)` contains only 461; no record at the tested multiples 46,69,92,115,138. [Optional local lookup](Known.py).

**Targeted tests.** [Driver](Probe.py) uses GMP-ECM 7.0.6 and its GMP 6.3.0 backend, measuring complete child CPU and elapsed wall, not extrapolating rates. P−1 preloads 23 because all remaining prime factors have order 23 for `a`. Two P−1 bounds and two Lucas P+1 settings are distinct from earlier campaigns. Twenty higher B1=3,000,000 Suyama curves (fixed sigma = 2026120200..219), plus a bounded B1=15,000,000 campaign with fresh sigmas. No install, upload or remote factor service. Exact GMP stage-2 bounds can be rounded up from requests; the verbatim engine output and requested arguments are both retained. [Aggregated measurements](Measurements.json) · [aggregation script](Pack.py). A failed ECM/p±1 campaign rules out no individual factor size. **Outcome:** 4 complete P±1 tests, 20 complete 3M curves, 6 complete 15M curves and one 15M curve censored after 23.006 CPU s. No factor. GMP subprocess total 416.504 CPU s / 417.873 summed wall s (some lanes overlap). Including the 10^12 sieve and independent 10^11 checkpoint, 573.161 CPU s, about 9.55 CPU minutes. No global installation; no unbounded retry. Search restart would use a genuinely new sigma or SNFS, not repeat these bounds.

**Deterministic order sieve.** `gcd(C, a(a−1)·23·461)=1`. Thus every prime divisor q of C has `ord_q(a)=23` and is necessarily `1 mod 46`. The [segmented sieve](OrderScan.cpp) enumerates `46k+1`, `k≥1`, crossing off multiples of every prime `p≤sqrt(bound)` coprime to 46, beginning no earlier than `p²`. A candidate survives iff prime. Test `a^23 mod q=1` with exact unsigned 128-bit products; discard order-1 candidates; handle 461 separately (C mod 461 = 3). The [complete receipt](SieveReceipt.txt) records **1,709,453,873** progression primes through 10^12 (last 999999999091), only 461 hit; thus **every prime divisor of C exceeds 10^12** in 145.731 CPU / 145.735 wall seconds. A separate run using the final explicit exception guards confirmed the 10^11 checkpoint (187,183,678 progression primes). An independent SymPy check through 10^7 found 30,164 candidate primes, last 9,999,481, and only 461 with order 23. The largest sieve run is a least-prime-factor bound only, not an OPN contradiction by itself. In particular C≡1 mod 4: a 3-mod-4 ordinary prime to odd multiplicity is not forced by that residue.

**SNFS is a handoff, not a run.** No installed CADO/lasieve/msieve/yafu located. [Exact polynomial generator](Special.py) checks `f(x)=x^d−a`, `g(x)=x−a^(24/d)` for `d=3,4,6,8`: `f(a^(24/d))=a(a−1)461 C`, and `f` is Eisenstein at the prime a. For d=6 the common root is 125858359756012347072132241; for d=4 it is 1411962300855858658347137353582183455289. On a host with a prepared NFS toolchain, score d=4 and 6 (and test nearby degrees), tune skew/alpha, pilot lattice sieving before committing to full relation collection. No special-NFS relation, dependency or factor is claimed here.

```sh
python3 -I -B StudyDec02/Factor22/Probe.py pm --ecm /path/to/ecm
python3 -I -B StudyDec02/Factor22/Probe.py deeper --ecm /path/to/ecm
python3 -I -B StudyDec02/Factor22/Probe.py ecm --ecm /path/to/ecm
python3 -I -B StudyDec02/Factor22/Probe.py high --ecm /path/to/ecm
python3 -I -B StudyDec02/Factor22/Pack.py
python3 -I -B StudyDec02/Factor22/Special.py 6
c++ -O3 -std=c++17 StudyDec02/Factor22/OrderScan.cpp -o /tmp/OrderScan
/tmp/OrderScan 1000000000000
```
