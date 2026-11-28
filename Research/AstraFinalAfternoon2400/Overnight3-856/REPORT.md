# (3,856) E3, alpha = 1, multiplier windows (m = 1, 5, 17 and optional m <= 1001), 680 <= s <= 856 -- certificate report

**Tasks:** team task board `task-5` (m = 1) and `task-7` (extend to m = 5, 17; optional m <= 1001),
owner `root3-856`, branch `overnight-frontier-2400`. No branch switch, no commits. All new files
are confined to `Research/AstraFinalAfternoon2400/Overnight3-856/`.

**Status: complete.** For the canonical root (3,856), external Euler prime, alpha = 1, window
680 <= s <= 856, with q = 2m*3^s - 1 the only candidate Euler prime per (m,s):

| scope | candidates | composite certs | family-covered | SURVIVORS (prime q, open branches) |
|---|---:|---:|---:|---:|
| m in {1, 5, 17} (required) | 531 | 530 | 315 | **1: (m,s) = (17, 827)** |
| m <= 1001, gcd(m,6)=1 (optional) | 59,118 | 58,904 | 41,230 | **214** (full list in section 5) |

`m = 1` and `m = 5` are **fully excluded** in the window (177/177 composite each). For `m = 17`,
176/177 are composite and exactly one depth survives: **q = 34*3^827 - 1 is PRIME** (397 digits),
external (q does not divide sigma(3^856)), with a complete Lucas n+1 primality proof. In the
optional m <= 1001 enumeration there are 214 genuine primes, all listed explicitly in the
certificate and in section 5, all with Lucas n+1 primality proofs. Survivors are **open
Euler-prime candidate branches, reported and not hidden**; they are not failures. Nothing is
unresolved.

This report does **not** close the canonical (3,856) key and does **not** close any shard.

---

## 1. Exact conditional scope

### 1.1 Inputs (theory, cited not re-proved here)

Let N be odd perfect, N <= 10^2400, 3^856 || N, and 7, 11, 13, 19, 31 not dividing N (canonical
root (3,856)). Work in the **E3 domain**: the unique Euler prime q satisfies q || N (alpha = 1),
q is **external** (q does not divide sigma(3^856)), and s := v3(q+1) > 0. Write

    q + 1 = 2 * 3^s * m ,   m odd,   gcd(m, 6) = 1.

Theory input for the window (PR #15 branch `Research/LiteratureBreakthrough2400/MultiplierWindows.md`,
`VerificationPlan.md` item 2; root-3 source windows in
`Research/AstraFinalAfternoon2400/Three/Proof856.md`, `Proof856Prefix.md`,
`Audit/Root3x856Receipt.md`):

* **upper bound s <= 856**: sigma(q^1) = q+1 divides sigma(N) = 2N and v3(2N) = v3(N) = 856, so
  s = v3(q+1) <= 856 (every Euler prime, any m).
* **lower bound s >= 680**: every Euler prime is emitted by an ordinary component; if that emitter
  lies on the support of sigma(3^856) the size bound of `Proof856.md` (refined in
  `Proof856Prefix.md`) gives s >= 680, if outside the support s >= 699. Hence s >= 680 for all m.

So for a declared multiplier set M the full candidate set is
`q_{m,s} = 2*m*3^s - 1`, m in M, 680 <= s <= 856. An Euler prime must be prime, so a
compositeness proof removes that (m,s); a genuine prime remains an open candidate branch.
The multiplier sets {1,5,17} (required) and {odd m <= 1001, gcd(m,6)=1} (optional, 334 values)
are **declared scopes**, not exhaustions of all m.

### 1.2 The integers

For fixed m the candidate is q_{m,s} = 2*m*3^s - 1, so q+1 = 2*m*3^s and v3(q+1) = s,
q_{m,s} ≡ 1 (mod 4) as an Euler prime requires. Sizes: q_{1,s} 325..409 digits, q_{5,s} 327..410,
q_{17,s} 328..410; in the optional range 327..412 digits. All satisfy q < 10^2400. The object to
exclude is the primality of q_{m,s} itself -- not Phi_857(3), not a divisor table of it.

---

## 2. Congruence proper-factor families (derived from first principles)

For a prime p with r = ord_p(3), if 2m*3^e ≡ 1 (mod p) then p | 2m*3^s - 1 for every s ≡ e (mod r).

**Required certificate (m = 1, 5, 17).** m=1 uses the four paper families; m=5, m=17 use all
families with at least two window members from an exhaustive discovery enumeration of primes
p <= 300000 (exact order of 3 and discrete logarithm, `families_%d.json`).

| m | families | union coverage | theory-named families present |
|---|---:|---:|---|
| 1 | 4 | 90 | s≡1(4)->5; s≡4(6)->7; s≡4(11)->23; s≡6(30)->31 |
| 5 | 22 | 91 | **10 ≡ 3 (mod 7), ord_7(3)=6 => s≡5 (mod 6) => 7 | 10*3^s-1** (29 members) |
| 17 | 23 | 134 | **34 ≡ -1 (mod 7) => s≡3 (mod 6) => 7 | q** (30); **34 ≡ 1 (mod 11), ord_11(3)=5 => s≡0 (mod 5) => 11 | q** (36); p=5: s≡2 (mod 4) (44) |

The document's caution about m=5 mod 11 is confirmed: there is no p=11 family for m=5
(10 ≡ -1 (mod 11) and ord_11(3) = 5, so 3^s ≡ -1 (mod 11) has no solution).
m=5 also has families (p,ord,e): (17,16,13),(19,18,7),(29,28,1),(31,30,16),(37,18,6),(43,42,32),
(53,52,40),(71,35,31),(79,78,12),(83,41,11),(89,88,2),(103,34,25),(107,53,19),(113,112,17),
(127,126,93),(157,78,23),(191,95,86),(271,30,18),(277,69,55),(613,102,40),(1321,55,9).
m=17 also has (19,18,13),(29,28,18),(31,30,29),(37,18,8),(43,42,19),(47,23,19),(53,52,33),
(61,10,2),(79,78,53),(89,88,66),(101,100,1),(103,34,18),(107,53,45),(131,65,3),(139,138,132),
(181,45,29),(191,95,43),(307,34,19),(541,135,25),(1091,109,86).

The verifier independently re-checks each family: p prime, exact order of 3, the congruence
2m*3^e ≡ 1 (mod p), the member list {s ≡ e mod r}, and the exact integer division
q_{m,s} % p == 0 with 1 < p < q_{m,s}.

**Optional certificate (m <= 1001).** Families are enumerated systematically: for every prime
p <= 300000 the powers 3^e (mod p) are tabulated and for every m the target (2m)^{-1} (mod p) is
looked up; classes with >= 2 window members are families. This gives 8,573 families and union
coverage 41,230 of 59,118 candidates. (For m=1 this systematic criterion yields 20 families /
coverage 122 -- a superset of the four paper families used in the required certificate; both
certificates are valid.)

---

## 3. The remaining (m,s): compositeness certificates

For every (m,s) not covered by a family the certificate contains a rigorous compositeness
certificate of one of these forms:

* **explicit strict prime divisor** p of q_{m,s}: 1 < p < q_{m,s}, exact division
  q_{m,s} % p == 0, p < 2^64 with deterministic Miller-Rabin primality (bases
  2,3,5,7,11,13,17,19,23,29,31,37). Sources: in-repo segmented sieve of all primes p < 10^9
  (`scan_factors.cpp`, `scan_factors2.cpp`, discovery only), order-3 discrete-log scan of primes
  p <= 300000 (optional certificate), and factordb API hints -- each hint re-divided exactly and
  re-proved prime in-repo.
* **base-2 Fermat witness**: gcd(2,q)=1 (q odd) and pow(2, q-1, q) != 1, hence q composite by
  Fermat's little theorem. (The verifier also supports Miller-Rabin and nontrivial-gcd witnesses;
  the build falls back to them if ever needed, but neither was needed.)
* any (m,s) where base-2 Fermat passes is re-examined for primality; only a fully proved prime
  becomes a survivor.

Counts: required certificate m=1: 87 records (81 with divisors, 87 Fermat witnesses);
m=5: 86 (79 divisors); m=17: 42 (30 divisors) + 1 survivor. Optional certificate: 17,674 records
of which 9,984 carry an explicit divisor and 7,690 are Fermat-only.

Fermat-only indices of the required scope (bounded search found no explicit divisor; compositeness
still fully proved): m=1 {680, 691, 692, 740, 743, 800}; m=5 {686, 703, 732, 750, 802, 811, 850};
m=17 {703, 721, 727, 731, 739, 773, 797, 804, 811, 816, 828, 851}.

---

## 4. Genuine survivors (prime q, open Euler-prime branches)

### 4.1 Required scope: (m,s) = (17, 827)

    q = 34 * 3^827 - 1 = 2*17*3^827 - 1     (1316 bits, 397 decimal digits)

* q + 1 = 2*17*3^827, so v3(q+1) = 827 (in the window) and m = 17; q ≡ 1 (mod 4).
* **q is external**: q does not divide sigma(3^856) = (3^857 - 1)/2 (checked exactly).
* **q is prime**, proved by the **Lucas n+1 theorem** (Brillhart-Lehmer-Selfridge 1975, Theorem 4;
  statement e.g. at <https://t5k.org/prove/prove3_2.html>): if n > 1 odd, Jacobi(d|n) = -1, and for
  every prime factor r of n+1 there are coprime p,q with p^2-4q = d such that U(n+1) ≡ 0 (mod n)
  and U((n+1)/r) != 0 (mod n) (U = Lucas sequence of parameters p,q), then n is prime.  Here
  n+1 = 2*17*3^827 is completely factored and **d = 5** works with per-r parameters
  (p,q) = (7,11) for r=2 and (1,-1) for r=3 and r=17: Jacobi(5|q) = -1, U(q+1) ≡ 0 (mod q), and
  U((q+1)/2), U((q+1)/3), U((q+1)/17) are all non-zero mod q (396..397-digit residues stored in
  the certificate and re-derived by the verifier).
  Consequently q is prime unconditionally (rank-of-apparition argument: for any prime divisor P of
  a composite q the rank r(P) would be divisible by q+1, giving P >= q, impossible).
* q is therefore a **genuine survivor**: a prime external Euler-prime candidate at (17,827).
  Whether it completes to a full odd perfect N <= 10^2400 is outside this certificate and open.

*Note:* an earlier draft mistakenly used q-1 = 2m*3^s for a Pocklington n-1 proof; in fact
q-1 = 2(m*3^s - 1) is not factored. The proof uses the n+1 side (q+1 fully factored), which is
the correct route.

### 4.2 Optional scope m <= 1001: 214 survivors

All 214 are prime external candidates, each with a full Lucas n+1 certificate (single
discriminant d with per-prime-factor (p,q) pairs; the same verifier checks them). They are listed
exactly in `certificate_m_le_1001.json`; grouped by multiplier m (s values):

    7:[776] 13:[682,777] 17:[827] 19:[681,693] 23:[751] 31:[763] 49:[746] 59:[749]
    65:[735,751] 67:[799] 71:[842] 77:[693,755,829] 79:[737,810] 85:[725,776] 107:[769]
    109:[785] 115:[818] 121:[683,791,856] 125:[856] 133:[855] 155:[689,702,750]
    157:[719,764] 161:[796] 175:[774,779] 185:[839] 191:[791] 197:[711] 199:[788,838]
    205:[767] 221:[791,836] 227:[811] 235:[775] 251:[762] 253:[690,843] 259:[757] 271:[722]
    275:[715,814,852] 277:[820] 283:[714,821,853] 287:[729] 289:[805] 295:[758,776]
    301:[827] 317:[745,815] 323:[701,746] 335:[722] 337:[731] 341:[810] 355:[818] 359:[705]
    365:[827,842,852] 371:[719] 373:[694] 377:[712] 379:[681,745] 395:[811] 401:[816]
    413:[799] 415:[750] 419:[828] 421:[800] 433:[695,766] 439:[852] 445:[682,807]
    455:[719,742,752] 467:[709] 481:[786] 487:[807] 497:[837] 503:[809] 509:[704,769,824]
    511:[686] 515:[723,787] 517:[783] 521:[790,838] 523:[729] 533:[709,750] 553:[839]
    557:[717] 575:[824] 577:[809] 581:[782,803,834] 583:[713,795] 589:[744,764] 593:[786]
    601:[686] 623:[786] 629:[712] 635:[720] 641:[739,815] 649:[686,696] 655:[721,751]
    659:[836] 665:[762,855] 667:[847] 673:[713,839] 677:[849] 679:[761] 685:[724,730,834]
    703:[805] 707:[851] 719:[736,782] 725:[801] 727:[804] 731:[707] 737:[705,817] 743:[737]
    751:[816] 757:[813] 761:[848] 763:[687] 767:[751,845] 773:[706] 779:[706,726,844]
    793:[711] 797:[833] 799:[720] 803:[687,741] 805:[694,703,709] 809:[733] 815:[700]
    829:[685] 833:[838] 845:[738,780] 847:[813] 857:[804] 865:[722] 875:[781] 877:[693]
    881:[723] 893:[709,730] 899:[744,854] 905:[765] 907:[687] 913:[851] 925:[729,785]
    929:[822] 935:[680,723,800] 937:[767] 941:[754] 943:[686,691] 967:[745] 971:[787]
    977:[681,831] 979:[789,809,821] 983:[714] 989:[786,790] 991:[680] 995:[685]

(149 of the 334 multipliers have at least one survivor; q sizes 327..412 digits.) The higher
survivor density than a naive 1/log estimate comes from the linear form q = (2*3^s)*m - 1 with
fixed smooth coefficient 2*3^s, whose prime density carries the factor 3 = (2*3^s)/phi(2*3^s);
it is a numerical observation, not used as a proof -- every listed q has an exact primality proof.

---

## 5. Machine verification

All commands are stdlib-only and run from this directory.

Required certificate (m = 1, 5, 17), exit status 0:

    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate_m1_m5_m17.json

    PASS [v2] scope: root=(3,856), external Euler, alpha=1, m in [1, 5, 17], s in [680,856]
    PASS [v2 m=1] 177/177 composite (90 family + 87 records), 0 survivor(s)
    PASS [v2 m=5] 177/177 composite (91 family + 86 records), 0 survivor(s)
    PASS [v2 m=17] SURVIVOR s=827: q = 34*3^827 - 1 is PRIME (397 digits), external; open branch
    PASS [v2 m=17] 176/177 composite (134 family + 42 records), 1 survivor(s)
    PASS [v2] totals: {'indices': 531, 'family_covered': 315, 'remaining': 216,
                       'records': 215, 'survivors': 1}
    PASS [v2] VERDICT: m=1 and m=5 fully excluded in [680,856]; m=17 has exactly one genuine
              prime survivor (m,s)=(17,827), listed and NOT hidden.
    certificate sha256 = 594cec00abfe3b318b94a396c4e57a642b9631fea23edd20de2d41958ef0d073
    EXIT 0

Optional certificate (m <= 1001), exit status 0, wall time ~142 s on this machine:

    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate_m_le_1001.json

    PASS [v2] scope: root=(3,856), external Euler, alpha=1, m = 334 values in [1,1001], s in [680,856]
    PASS [v2] totals: {'indices': 59118, 'family_covered': 41230, 'remaining': 17888,
                       'records': 17674, 'survivors': 214}
    PASS [v2] VERDICT: 334 declared multipliers x 177 depths = 59118 candidates: 58904 composite,
              214 genuine prime SURVIVORS (each with a Lucas n+1 primality proof, all listed)
    certificate sha256 = 66044847bf271ee5dee5f8c3f331247967b050da6f9704beb126a7ec4d5cab2f
    EXIT 0

Legacy task-5 certificate (m = 1 only), exit 0:
`python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json`
(90 family + 87 records, 177/177 composite, sha256
`4d53f948427a10f4a29c87a097a4febddc3c28fb08c3b30b44361ec598ec714a`).

**Adversarial (mutation) test.** `python tamper_test.py` accepts the honest required certificate,
rejects 15 deliberate corruptions (family prime, family membership, family_covered, explicit
divisor, dropped/duplicate records, invalid Fermat base, scope multiplier list, counts_total,
cleared survivor list, tampered survivor discriminant, tampered U((q+1)/r) residue, truncated
n+1 factorization, flipped external flag, survivor inserted as composite record), and confirms the
legacy v1 certificate also verifies. Result: `PASS: all 15 mutations rejected; verifier checks are
load-bearing`.

---

## 6. Provenance and independence

* Every statement is exact integer arithmetic re-run by the verifier; no primality of any large
  number is assumed. Survivor primality is proved by the standard Lucas n+1 theorem whose numeric
  conditions the verifier re-computes from scratch; no BPSW probable-prime result is a proof.
* No public table row (Williams-Zarnke, Williams 1981, OEIS A003307 b-file, Fiorentini table 484)
  is used as evidence; in particular no blank row is used as a proof.
* Congruence families were obtained by exhaustive discovery enumeration (primes p <= 300000); the
  verifier re-proves each family's congruence, exact order and exact integer division.
* Factordb API was used only to *locate* candidate divisors; every such integer is re-divided
  exactly and re-proved prime in-repo. The certificates remain valid if all discovery hints are
  discarded. The discovery programs are not part of acceptance.

---

## 7. Unresolved / open

* Required scope: the single open branch **(m,s) = (17, 827)** (prime external q). Every other
  (m,s) for m in {1,5,17} is proved composite.
* Optional scope m <= 1001: 214 open branches, listed in section 4.2; every other candidate is
  proved composite.
* No (m,s) is "unresolved" in the sense of missing a certificate: every candidate is either
  proved composite or proved prime (hence open by nature). The 7,690 Fermat-only optional records
  and the 25 Fermat-only required records lack an explicit divisor but their compositeness is
  proved, so they are not open.
* Unlisted multipliers m > 1001 are outside the declared optional scope; multipliers other than
  {1,5,17} are outside the required scope.

## 8. What these certificates do NOT establish

* They do not close the canonical exact key (3,856): the survivors are open; unlisted multipliers,
  internal Euler roles and alpha != 1 are untouched.
* They do not close any canonical shard.
* {1,5,17} and m <= 1001 are declared scopes, not exhaustions of all multipliers.
* They do not reprove the theory inputs of section 1.1 (v3 balance and Proof856/Proof856Prefix
  lower bounds); those are cited from the repository's verified results.

---

## 9. Files, digests, reproduction

| file | role | sha256 |
|---|---|---|
| `certificate_m1_m5_m17.json` | required v2 certificate (m=1,5,17; 531 indices) | `594cec00abfe3b318b94a396c4e57a642b9631fea23edd20de2d41958ef0d073` |
| `certificate_m_le_1001.json` | optional v2 certificate (m<=1001; 59,118 indices, 214 survivors) | `66044847bf271ee5dee5f8c3f331247967b050da6f9704beb126a7ec4d5cab2f` |
| `certificate.json` | legacy v1 (task-5, m=1) certificate, unchanged | `4d53f948427a10f4a29c87a097a4febddc3c28fb08c3b30b44361ec598ec714a` |
| `verify_certificate.py` | acceptance verifier (stdlib only; handles v1 and v2, any declared multiplier set) | (final answer) |
| `build_certificate_v2.py` | builds the required v2 certificate from discovery data | |
| `build_certificate_m_le_1001.py` | builds the optional v2 certificate | |
| `build_certificate.py` | builds the v1 certificate | |
| `scan_factors.cpp`, `scan_factors2.cpp` | discovery-only small-prime scans (m=1; general m) | |
| `families_5.json`, `families_17.json` | discovery enumeration of congruence families, p <= 300000 | |
| `factors_local_sieve.json`, `factors_m5_1e9.txt`, `factors_m17_1e9.txt` | discovered divisors | |
| `factors_factordb_hints.json`, `factors_factordb_hints_m5m17.json` | factordb hint rows (discovery only) | |
| `tamper_test.py` | mutation test of the verifier | |
| `verify_m1001_out.txt` | captured optional verifier output | |

Reproduce:

    cd Research/AstraFinalAfternoon2400/Overnight3-856
    python build_certificate.py            # v1 (m=1)     -> certificate.json
    python build_certificate_v2.py         # required v2  -> certificate_m1_m5_m17.json
    python build_certificate_m_le_1001.py  # optional v2  -> certificate_m_le_1001.json (~7 min)
    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate_m1_m5_m17.json
    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate_m_le_1001.json
    python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json
    python tamper_test.py
