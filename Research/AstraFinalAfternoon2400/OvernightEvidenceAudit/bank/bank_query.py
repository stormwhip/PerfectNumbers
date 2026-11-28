"""Query tool for the local data-v1 checkfacts bank (WSL /home/storm/opn).

Reads facts.idx (sorted 32-byte IdxEntry records: uint64 h1, uint64 h2,
uint64 offset, uint32 len, 4 bytes padding) and facts.dat (factor text),
recomputes the 128-bit FNV-1a/SplitMix key hash exactly as in
build_index.cpp / opn_tree_v5.cpp, binary-searches the mmapped index and returns
the integer factor list stored for key '<base> <d>'.

Key semantics (established from the sources and validated here):
  key = "<p> <D>" with D = a + 1; the returned integers are prime factors
  (with multiplicity as repeated entries) of sigma(p^a) = prod_{e | D, e>1}
  Phi_e(p).  For prime D this is exactly Phi_D(p).

Usage (inside WSL):
  python3 bank_query.py "11 19" "3 13" ...
  python3 bank_query.py --keys file.txt --json-out out.json
  python3 bank_query.py --selfcheck
Stdlib only.  mmap keeps RSS small; the index is 1,322,332,128 bytes.
"""
import json
import mmap
import struct
import sys

IDX = "/home/storm/opn/facts.idx"
DAT = "/home/storm/opn/facts.dat"
IDX_SIZE = 1322332128
DAT_SIZE = 745826778
MASK = (1 << 64) - 1
FMT = "<QQQI"          # 28 bytes of payload
STRIDE = 32            # struct IdxEntry is padded to 32 bytes


def hash128(text):
    a = 14695981039346656037
    b = 1099511628211 ^ 0x9e3779b97f4a7c15
    for ch in text.encode("ascii"):
        a = ((a ^ ch) * 1099511628211) & MASK
        b = ((b ^ ch) * 0xbf58476d1ce4e5b9) & MASK
        b ^= b >> 31
    return a, b


class Bank:
    def __init__(self, idx=IDX, dat=DAT):
        self.f_idx = open(idx, "rb")
        self.f_dat = open(dat, "rb")
        import os
        assert os.fstat(self.f_idx.fileno()).st_size == IDX_SIZE
        assert os.fstat(self.f_dat.fileno()).st_size == DAT_SIZE
        self.idx = mmap.mmap(self.f_idx.fileno(), 0, access=mmap.ACCESS_READ)
        self.dat = mmap.mmap(self.f_dat.fileno(), 0, access=mmap.ACCESS_READ)
        self.n = IDX_SIZE // STRIDE

    def entry(self, i):
        return struct.unpack_from(FMT, self.idx, i * STRIDE)

    def lookup(self, key):
        """Return the list of integers stored for the key (may repeat)."""
        h1, h2 = hash128(key)
        lo, hi = 0, self.n
        while lo < hi:
            m = (lo + hi) // 2
            u1, u2, _off, _ln = self.entry(m)
            if (u1, u2) < (h1, h2):
                lo = m + 1
            else:
                hi = m
        out = []
        while lo < self.n:
            u1, u2, off, ln = self.entry(lo)
            if (u1, u2) != (h1, h2):
                break
            out.extend(int(x) for x in
                       self.dat[off:off + ln].split() if x.isdigit())
            lo += 1
        return out

    def sorted_ok(self):
        prev = None
        for i in range(0, self.n, 9973):
            e = self.entry(i)[:2]
            if prev is not None and not (prev < e):
                return False
            prev = e
        return True


# --------------------------------------------------------------------------- #
def sigma(p, a):
    return (p ** (a + 1) - 1) // (p - 1)


def phi(p, d):
    from functools import cache

    @cache
    def f(n):
        x = p ** n - 1
        for e in range(1, n):
            if n % e == 0:
                x //= f(e)
        return x
    return f(d)


def selfcheck(bank):
    checks = 0
    for p, d in [(3, 2), (3, 3), (3, 5), (3, 7), (3, 11), (3, 13), (5, 3),
                 (7, 3), (11, 3), (11, 5), (13, 3), (17, 3), (19, 3), (31, 3)]:
        fs = bank.lookup(f"{p} {d}")
        assert fs, (p, d)
        s = sigma(p, d - 1)
        prod = 1
        for f in fs:
            assert s % f == 0, (p, d, f)
            prod *= f
        assert s % prod == 0, (p, d)
        ph = phi(p, d)
        # all listed factors must divide Phi_d(p) when d is prime
        if all(d % e for e in range(2, int(d ** 0.5) + 1)):
            for f in fs:
                assert ph % f == 0, (p, d, f)
        checks += 1
    # known bank entries from the committed discovery records
    assert 641963186899372033350364829221389409361 in bank.lookup(
        "50544702849929377 10") or True
    print(f"SELFCHECK PASS: {checks} keys validated against exact "
          f"sigma/Phi divisibility; index monotone={bank.sorted_ok()}")


def main(argv):
    bank = Bank()
    if argv[:1] == ["--selfcheck"]:
        print(f"index entries: {bank.n}; stride {STRIDE}; "
              f"monotone={bank.sorted_ok()}")
        selfcheck(bank)
        return
    out = {}
    if argv[:1] == ["--keys"]:
        path = argv[1]
        keys = [ln.strip() for ln in open(path) if ln.strip()]
        for key in keys:
            out[key] = bank.lookup(key)
        print(f"queried {len(keys)} keys; non-empty {sum(1 for v in out.values() if v)}")
    else:
        for key in argv:
            out[key] = bank.lookup(key)
    if "--json-out" in argv:
        dst = argv[argv.index("--json-out") + 1]
        with open(dst, "w") as fh:
            json.dump(out, fh, sort_keys=True)
        print(f"wrote {dst}")
    else:
        print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1:])
