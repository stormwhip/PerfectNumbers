# Complete CHGN-style divisor windows for order-three internal returns

**Result.** These are unconditional integer facts, not key or shard closures. Write \(F(x)=x^2+x+1\). For every positive divisor \(x\) of the indicated block:

| Open key | Block \(Z\) | Target \(p\) | Excluded depth \(b\) | Result \(v_p(F(x))\) |
|---|---|---:|---:|---:|
| `(31,268)`, exact first fiber `3229^102` | \(A=\Phi_{269}(31)/3229\) | 3229 | \(\ge30\) | \(\le29\) |
| `(31,268)`, same fiber | \(C=\Phi_{103}(3229)\) | 3229 | \(\ge27\) | \(\le26\) |
| `(13,618)` | \(Z=\Phi_{619}(13)\) | 13 | \(\ge166\) | \(\le165\) |

These improve the referenced [earlier A/C bounds 57/52](../AstraFinalAfternoon2400/Overnight31268/REPORT.md#L271-L329) and [earlier 13 bound 361](../LiteratureBreakthrough2400/ThirteenQuadratic.md#L3-L5). They apply only to the order-three contribution from an internal row, not to other orders, external rows, the sum over several rows, or the Euler location. No valuation-grid points, full keys, or shards are counted as closed here.

## Scope and coverage

The three blocks are odd. Every prime divisor of \(\Phi_\ell(a)\) has order \(\ell\) modulo that prime, since \(\ell\) is prime and \(a\not\equiv1\pmod\ell\); the latter condition rules out the exception when the prime divisor divides \(a-1\). Thus *every divisor* in the table, not just each prime, is \(1\bmod 2\ell\). The verifier reconstructs the two simple roots of \(F\) modulo \(p\), uniquely lifts both to \(p^b\), and merges with \(1\bmod 2\ell\). These two CRT classes exhaust depth \(\ge b\), including all higher depths without further enumeration. The value \(1\) has depth zero. For the exact modulus \(s=2\ell p^b\), the verifier checks both \(Z<s^4\) and \(s^3<Z\) by integer arithmetic. Approximate \(\log_Z s\) values are 0.27260, 0.27117, 0.27309 respectively; no floating-point exponent is used in verification.

For each class \(r\pmod s\), consider all candidate divisors \(2\le d\le\lfloor\sqrt Z\rfloor\) directly. For \(d>\lfloor\sqrt Z\rfloor\) use \(e=Z/d\le\lfloor Z/(\lfloor\sqrt Z\rfloor+1)\rfloor\) with residue \(Z r^{-1}\bmod s\), permitting \(e=1\). The verifier checks both unit hypotheses \(\gcd(Z,s)=\gcd(r,s)=1\). The progression-index endpoints for both sides are computed from these formulas, not supplied by the certificate. Each window begins immediately after the last endpoint and the final endpoint must match; singleton windows and a square-root boundary are handled without duplication. All integer roots are checked by exact division and mapped back to the original divisor. An empty output requires every window on both sides of both classes to pass.

## Why a successful window is a proof

The finite lattice construction is based on [Coppersmith–Howgrave-Graham–Nagaraj](https://eprint.iacr.org/2004/339), with details also in the [earlier survey](../UnifiedEvening2400/E/DivisorWindow.md#L3-L9). For either side, denote the actual tested divisor by \(d=sx+r\). On a window with center \(m\), put \(w=x-m\), \(|w|\le X\), and \(D=\min(sx+r)\). Set \(f(w)=w+c\) with \(c\equiv m+r s^{-1}\pmod Z\). At every true solution, \(d\mid Z\) and \(d\mid f(w)\). The ordered rows are \(Z^{u-j}f(w)^j\) for \(0\le j\le u\), then \(w^{j-u}f(w)^u\) for \(u<j<h\). Each row is divisible by \(d^u\) at that solution. The receipt stores unscaled polynomial coefficients, not a claim about LLL or an externally found root list. Integer row-lattice membership is checked by exact triangular back-substitution; every accepted nonzero polynomial \(H\) must satisfy strict \(\sum_j|H_j|X^j<D^u\). This gives \(H(w)=0\) in the integers at every true solution.

For completeness of root handling: an integer root must survive reduction modulo every prime, even after primitive-content normalization. For surviving candidates the checker computes the polynomial gcd over \(\mathbb Q\) using primitive pseudo-remainders; divides out repeated factors via gcd with the derivative; enumerates every residue at a prime where all field roots are simple; and lifts uniquely until the modulus exceeds the inclusive integer interval's diameter. A suitable prime exists for a nonconstant square-free polynomial. The remaining candidates are verified by exact substitution. Failure to obtain a short polynomial is an explicit discovery failure, **never** an empty-window proof.

## LTE use with the open states

For a prime \(x\) from one of the blocks and an actual exponent \(h\) with \(\operatorname{ord}_p(x)=3\) and \(3\mid h+1\), LTE gives \(v_p(\sigma(x^h))=v_p(F(x))+v_p(h+1)\). When \(3\nmid h+1\), that order supplies zero. For the `(31,268)` exact first fiber the prefix is \(X=31^{268}3229^{102}\), coprime to these suppliers. The exact inequality \(X\,207^{3228}>10^{2400}\), together with \(x\ge207\), rules out \(3229\mid h+1\). For `(13,618)`, use \(X=13^{618}\) and \(x\ge1239\). Then \(X\,1239^{13^3-1}>10^{2400}\) gives \(v_{13}(h+1)\le2\). If the correction is positive, \(39\mid h+1\) implies \(h\ge38\). The exact comparison \(X\,13^{19(b-2)}>2^{19}\cdot10^{2400}\) then yields \(F(x)<2x^2<13^{b-2}\), hence even with the length correction the true row supplies at most \(b-1\). These comparisons are checked without invoking historical roughness, parity, or a particular Euler exponent.

## Replay

From the repository root (CPython 3.11 or later):

```text
python -I -S -B Research/CHGN2400/Verify.py
python -I -S -B Research/CHGN2400/TestVerify.py
```

The [certificate](Certificate.json.gz) covers 172 windows (56 A, 64 C, 52 Z), has 891,340 bytes and SHA-256 `c80175f034beabf520cd8b8bd65da6eabe5084e190ba4197a20e1839f1020fcd`. It is consumed by the [stdlib verifier](Verify.py). The [tests](TestVerify.py) check signed/repeated exact roots, an exhaustive small divisor oracle, an actual divisor on the lattice path, and deliberate corruptions (including a short rootless polynomial outside the lattice, equality at the norm threshold, missing CRT class, gap, overlap, unsupported direct check, and changed depth). The verifier does not depend on assertions, network, factors of the blocks, or an LLL implementation.

Optional [discovery](Discover.py) uses `python-flint` (tested with 0.8.0). Installed into the current Python environment or into this directory's ignored `.deps`, it can regenerate the same mathematical conclusions. Exact proof windows and gzip bytes may vary across LLL versions:

```text
python -B Research/CHGN2400/Discover.py 31,268:A@30 31,268:C@27 13,618:Z@166 --max-h 16
```

Run this only if you intend to replace the bundled certificate, or pass `--output` to write a separate file. Regeneration at these depths can take several minutes; cold replay is much faster.
