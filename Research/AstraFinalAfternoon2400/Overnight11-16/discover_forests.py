#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DISCOVERY ONLY (not part of acceptance): try to grow conditional forest
leaves for the open (11,16) first-pivot exponents using the read-only WSL
factor bank /home/storm/opn (facts.idx / facts.dat) and the frozen ECPP DB.

This script is exploratory; the acceptance verifier is separate and
stdlib-only, and re-checks every prime with exact included chains.
"""
import sys, struct, json, gzip
from pathlib import Path
from math import gcd, prod
from hashlib import sha256

REPO = Path(r"E:/PerfectNumbers")
sys.path.insert(0, str(REPO / "Research/Nov25/Compose"))
import Compose as C

IDX = r"\\wsl.localhost\Ubuntu\home\storm\opn\facts.idx"
DAT = r"\\wsl.localhost\Ubuntu\home\storm\opn\facts.dat"
MASK = (1 << 64) - 1
IDXSZ = 32


def hash128(s):
    a = 14695981039346656037
    b = 1099511628211 ^ 0x9e3779b97f4a7c15
    for c in s.encode():
        a ^= c
        a = (a * 1099511628211) & MASK
        b ^= c
        b = (b * 0xbf58476d1ce4e5b9) & MASK
        b ^= b >> 31
    return a, b


class Bank:
    def __init__(self):
        self.fi = open(IDX, "rb")
        self.fd = open(DAT, "rb")
        self.fi.seek(0, 2)
        self.n = self.fi.tell() // IDXSZ
        self.cache = {}

    def lookup(self, key):
        if key in self.cache:
            return self.cache[key]
        h1, h2 = hash128(key)
        lo, hi = 0, self.n
        while lo < hi:
            mid = (lo + hi) // 2
            self.fi.seek(mid * IDXSZ)
            e = struct.unpack("<QQQI", self.fi.read(32)[:28])
            if (e[0], e[1]) < (h1, h2):
                lo = mid + 1
            else:
                hi = mid
        out = []
        k = lo
        while k < self.n:
            self.fi.seek(k * IDXSZ)
            hh1, hh2, off, ln = struct.unpack("<QQQI", self.fi.read(32)[:28])
            if (hh1, hh2) != (h1, h2):
                break
            self.fd.seek(off)
            out.extend(x for x in self.fd.read(ln).split(b" ") if x)
            k += 1
        out = [int(x) for x in out]
        self.cache[key] = out
        return out


ECPP = REPO / "Research/NightOrder/ECPP"


class PrimeChecker:
    def __init__(self):
        self.book = {}
        self.cert = {}

    def chain(self, q):
        key = str(q)
        if key not in self.book:
            h = sha256(key.encode()).hexdigest()[:24]
            p = ECPP / (h + ".json.gz")
            self.book[key] = (json.loads(gzip.decompress(p.read_bytes()))
                              if p.is_file() else None)
        return self.book[key]

    def isprime(self, q):
        if q < 2:
            return False
        if q < 2 ** 64:
            return C.pc.prime64(q)
        rows = self.chain(q)
        if not rows:
            return False
        z = q
        try:
            for row in rows:
                if z != row[0]:
                    return False
                z = C.pc.level(*row)
        except Exception:
            return False
        if not C.pc.prime64(z):
            return False
        self.cert[str(q)] = rows
        return True


PC = PrimeChecker()
BANK = Bank()


def divisors(z, f):
    """Known prime divisors of sigma(z^f) from bank cyclotomic factor lists."""
    S = (z ** (f + 1) - 1) // (z - 1)
    K = set()
    for h in range(2, f + 2):
        if (f + 1) % h == 0:
            for q in BANK.lookup(f"{z} {h}"):
                if q > 2 and S % q == 0 and PC.isprime(q):
                    K.add(q)
    Z = S
    while Z % 2 == 0:
        Z //= 2
    for q in K:
        while Z % q == 0:
            Z //= q
    if Z > 1 and PC.isprime(Z):
        K.add(Z)
    return K


def build_leaf(s, head, rounds=6, verbose=False):
    D = s.D
    roots = sorted(q for q in divisors(*max(s.rows.items(), key=lambda kv: kv[0]))
                   if q not in s.rows and q not in s.bad and D % q == 0)
    owners = {}
    best = 0
    rec = None
    for rnd in range(rounds + 1):
        F = C.Forest(s, roots, owners, head, record=True)
        b, z = F.lower()
        if b > best:
            best = b
            rec = (list(roots), sorted(owners.items()), head)
        if b > C.B:
            break
        w = [] if b > C.B else list(F.witness(z))
        add = {}
        for p, e, CC in w:
            if CC <= 1:
                continue
            for q in divisors(p, e):
                if q not in F.V and q not in s.rows and q not in s.bad and D % q:
                    add.setdefault(q, p)
        if not add:
            break
        owners.update(add)
        if verbose:
            print("   round", rnd, "digits", len(str(b)), "add owners", len(add))
    return best, rec


def main():
    p, e = 11, 16
    t = 50544702849929377
    opens = [int(x) for x in sys.argv[1:]] or [
        1, 2, 4, 6, 8, 12, 16, 18, 22, 24, 28, 30, 36, 40, 42, 46, 52, 60]
    for f in opens:
        s = C.State([(p, e), (t, f)])
        if s.conflict:
            print("f", f, "conflict!", flush=True)
            continue
        D = s.D
        # roots = known prime divisors of D
        rs = sorted(q for q in divisors(t, f)
                    if q not in s.rows and q not in s.bad and D % q == 0
                    and PC.isprime(q))
        tail = 1
        for q in rs:
            tail *= q
        print("f", f, "D digits", len(str(D)), "known roots", len(rs),
              "root product digits", len(str(tail)),
              "base digits", len(str(s.base)),
              "euler", s.fixed_euler, flush=True)
        best, rec = build_leaf(s, 120, rounds=4, verbose=True)
        print("   forest digits", len(str(best)), ">B", best > C.B,
              "roots", len(rec[0]) if rec else 0,
              "owners", len(rec[1]) if rec else 0, flush=True)


if __name__ == "__main__":
    main()
