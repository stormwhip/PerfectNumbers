"""Replay new fifth-power Euler pair exclusions on (31,268):f102.

This small replay depends on the pinned historical 1/8 reserve theorem. It
regenerates the ordinary supply bank and does not run the historical capacity
proof or trust any factoring/search output except as named divisor witnesses.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LO, HI = 10_000_000, 11_200_000
BAN = 7 * 11 * 19
REBATED = {138902479, 104638903, 14716545665249, 325315045204823183}
EXPECTED = {(0, 0): (3352, 2651), (1, 0): (514, 395), (2, 0): (23, 18), (0, 1): (6, 4)}
DIGEST = "69286b1313bb59b5611c86d840698293cb0970533d29a05b207a10ff9c8d81ca"
WINDOWS = (
    (LO, HI, "Origin31Fifth.json", DIGEST, EXPECTED, 3068, 468, 11013269, 1528),
    (HI, 11_400_000, "Origin31FifthNext.json",
     "e25037198b98dfcea22049dba0323c2fb25f73b961ad4919dc4c15b72fb4db53",
     {(0, 0): (571, 455), (1, 0): (84, 60), (1, 1): (1, 1)}, 516, 74, 11336557, 267),
)


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate receipt key")
    return result


def _near(improved, getk, net, facts, prime, value):
    """Four witnesses in the old near verifier's unenumerated mod-3 class."""
    X, Y, D, P, S, B = facts
    expected = {"1289": (0, 0), "5153": (0, 0), "7001": (1, 0), "7757": (0, 0)}
    raw = (HERE / "Certificates/Origin31Mod3.json").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == "b4eb851d61c3d442a3ecb22a62800e27bfa0669b19de6acf57d43f59adde269b"
    rows = json.loads(raw, object_pairs_hook=_object)
    assert rows.keys() == expected.keys()

    def sig(r, h):
        return (r**(h+1)-1)//(r-1)

    for token, (i, j, forest) in rows.items():
        q = int(token)
        assert 1000 < q < 10**7 and q % 28 == 1 and q % 3 == 2 and prime(q)
        assert gcd(q * (q+1), BAN*P*S) == 1 and gcd(q, X*D) == 1 and q not in REBATED
        z = sig(q, 5)
        assert gcd(z, BAN) == 1 and (value(z, P), value(z, S)) == (i, j) == expected[token]
        seen = REBATED | {q}

        def walk(z, trees):
            result = Fraction(1)
            assert z % prod(r for r, _, _ in trees) == 0
            for r, tail, by in trees:
                assert r not in seen and 2 < r < 2**64 and prime(r) and gcd(r, 2*X*D*BAN) == 1
                seen.add(r)
                assert 2 <= tail <= 8 and tail % 2 == 0
                legal = {h for h in range(2, tail, 2) if gcd(sig(r, h), BAN) == 1}
                assert len(by) == len(legal) and {h for h, _ in by} == legal
                prices = [net(r, tail)[0]]
                for h, children in by:
                    zz = sig(r, h)
                    flow = P**value(zz, P) * S**value(zz, S)
                    prices.append(Fraction(r**(20*h), flow**39) * walk(zz, children))
                result *= min(prices)
            return result

        w = walk(z, forest)
        k = (getk(improved, 268-i, 101-j)+15)//16
        m = P**i * S**j
        assert Y % m == 0
        assert X**40 * D**5 * (Y//m)**78 * q**200 * w.numerator**2 > B**40 * 2**(2*k) * w.denominator**2
    print("PASS four exact Euler pairs in the omitted historical near mod-3 class")


def main():
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    hist = HERE.parent / "Dec02Frontier2400"
    sys.path[:0] = [str(hist), str(HERE.parent / "DualKeyBreakthrough2400/Theory")]
    from VerifyOrigin61 import X, Y, D, P, S, B, prime, value
    from ReserveGrid import improved, getk
    from FastOriginNet import net
    assert (P, S, B, X, Y) == (31, 3229, 10**2400, 31**268 * 3229**102, 31**268 * 3229**101)
    assert 3**5099 > B
    assert 10**7 == WINDOWS[0][0] < WINDOWS[0][1] == WINDOWS[1][0] < WINDOWS[1][1] < 10**8
    record = json.loads((HERE / "Results.json").read_bytes())["scoped_replays"]["31x268.f102"]
    assert record["windows"] == [[lo, hi, closed, sum(n for n, _ in classes.values())]
                                 for lo, hi, _, _, classes, closed, *_ in WINDOWS]
    assert record["replay"] == "Origin31.py" and record["separate_near_pairs"] == 4
    assert min(REBATED) > WINDOWS[-1][1] and gcd(D, X) == 1
    bank = improved()
    for window in WINDOWS:
        _window(window, bank, getk, net, (X, Y, D, P, S, B), prime, value)
    _near(bank, getk, net, (X, Y, D, P, S, B), prime, value)


def _window(window, bank, getk, net, facts, prime, value):
    X, Y, D, P, S, B = facts
    lo, hi, file, digest, expected, proved, split_count, weakest_q, mod3 = window
    raw = (HERE / "Certificates" / file).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == digest
    entries = json.loads(raw, object_pairs_hook=_object)
    assert len(entries) == proved and sum(int(q) % 3 == 2 for q in entries) == mod3
    # q ≡ 1 mod 4, and unless q=7 the ban forces q ≡ 1 mod 7.
    assert [r for r in range(1, 7) if sum(r**e for e in range(6)) % 7] == [1]
    qualified = {}
    for q in range(lo + 1 + (-lo) % 28, hi + 1, 28):
        if gcd(q * (q + 1), BAN * P * S) != 1 or not prime(q):
            continue
        z = (q**6 - 1) // (q - 1)
        if gcd(z, BAN) != 1:
            continue
        assert gcd(q, D * X) == 1 and q not in REBATED
        i, j = value(z, P), value(z, S)
        assert 0 <= i <= 268 and 0 <= j <= 101
        qualified[q] = (i, j)
    bases = {}
    for i, j in set(qualified.values()):
        k = (getk(bank, 268 - i, 101 - j) + 15) // 16
        assert Y % (m := P**i * S**j) == 0
        bases[i, j] = X**40 * D**5 * (Y // m)**78, 2**(2*k)
    visited = Counter()
    splits = 0
    weakest = None
    for token, row in entries.items():
        q = int(token)
        assert token == str(q) and len(row) == 4
        i, j, roots, split = row
        assert qualified[q] == (i, j)
        avoid = REBATED | {q}

        def owner(r):
            assert 2 < r < 2**64 and r not in avoid and gcd(r, D*X*BAN) == 1 and prime(r)
            avoid.add(r)

        # Verify each distinct owner belongs to the exact output of its parent.
        for r in roots:
            owner(r)
        assert ((q**6 - 1) // (q - 1)) % prod(roots) == 0
        w = prod(net(r, 2)[0] for r in roots if split is None or r != split[0])
        if split is not None:
            r, children = split
            assert r in roots
            for s in children:
                owner(s)
            z = r*r + r + 1
            assert z % prod(children) == 0
            branch = net(r, 4)[0]
            if gcd(z, BAN) == 1:
                m = P**value(z, P) * S**value(z, S)
                branch = min(branch, Fraction(r**40, m**39) * prod(net(s, 2)[0] for s in children))
            else:
                assert not children
            w *= branch
            splits += 1
        w = Fraction(w)
        n, d = bases[i, j]
        n *= q**200 * w.numerator**2
        d *= w.denominator**2
        assert n > B**40 * d
        if weakest is None or n * weakest[1] < d * weakest[0]:
            weakest = n, d, q
        visited[i, j] += 1
    assert splits == split_count and weakest[2] == weakest_q
    census = Counter(qualified.values())
    assert {k: (v, visited[k]) for k, v in census.items()} == expected and sum(visited.values()) == proved
    assert B**40 * weakest[1] < weakest[0] < (10*B)**40 * weakest[1]
    print(f"PASS ({lo},{hi}] {proved}/{len(qualified)} exact Euler pairs, {splits} price splits; weakest {weakest_q}", flush=True)


if __name__ == "__main__":
    main()
