"""Check exact (7,10) first fibers and any V22 proofs saved beside this file."""
from hashlib import sha256
import json
import importlib.util
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "Research/ProofTreeV22")]
from BigPrime import prime64
from Verify import verify_summary

P, E, Q, OTHER, BAN = 7, 10, 293459, 1123, 19
B = 10**2400
HISTORICAL = {186, 194, 202, 208, 214, 216, 218}


def sigma(p, a):
    return (p**(a+1)-1)//(p-1)


def domain():
    if not all(prime64(p) for p in (P, Q, OTHER, BAN)) or sigma(P,E) != Q*OTHER or Q % 4 != 3:
        raise ValueError("invalid pivot")
    # The domain contains every possible first valuation. The elementary
    # lower bound pays any further 1123 output as well: it comes from the
    # distinct actual Q-row and multiplies the one unit from the P-row.
    f, legal = 2, []
    while P**E*Q**f*OTHER <= B:
        s = sigma(Q, f)
        d = s
        for p in (P, Q):
            while d % p == 0:
                d //= p
        if s % BAN and P**E*Q**f*OTHER*d <= B:
            legal.append(f)
        f += 2
    if len(legal) != 97 or not HISTORICAL <= set(legal):
        raise ValueError("baseline mismatch")
    # Report also the first integer at which the same bare bound exceeds B;
    # the prior integer is even/odd independently of the legal parity.
    raw_tail = f - (P**E * Q**(f-1) * OTHER > B)
    return legal, raw_tail, f


def seed(f):
    return f"V22SEED1\nbound 2400\nexact 7 10\nexact 293459 {f}\npresent 1123\nban 19\n"


def replay_history():
    if not __debug__:
        raise ValueError("historical verifier uses assertions; do not use -O")
    old = ROOT / "Research/FlashOvernight2400/Keys7low"
    spec = importlib.util.spec_from_file_location("history7low", old/"Verify7low.py")
    if not spec or not spec.loader:
        raise ValueError("missing historical kernel")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    def certified(book, p):
        if p < 2**64:
            return prime64(p)  # 2 may occur inside Pocklington even though not a forest base
        if str(p) in book.ecpp:
            return book.prime(p)
        rec = book.pock[str(p)]
        factors = [(int(q), int(k)) for q,k in rec['factors']]
        qs = {q for q,_ in factors}
        if len(qs) != len(factors) or not all(2 <= q < p and k > 0 for q,k in factors):
            raise ValueError("malformed Pocklington factorization")
        F = prod(q**k for q,k in factors)
        if (p-1) % F or F*F <= p or not all(certified(book,q) for q in qs):
            raise ValueError("insufficient certified Pocklington mass")
        w = {int(q): int(a) for q,a in rec['witness'].items()}
        if set(w) != qs or any(pow(a,p-1,p) != 1 or gcd(pow(a,(p-1)//q,p)-1,p) != 1 for q,a in w.items()):
            raise ValueError("invalid Pocklington witness")
        return True

    found = {}
    for f in sorted(HISTORICAL):
        raw = json.loads((old/'certs'/f'10_{f}.json').read_bytes())
        P0 = [(P,E),(Q,f)]
        if (raw['key'] != [P,E] or raw['pivot'] != Q or raw['first'] != f
                or [(p,a) for p,a in raw['prefix']] != P0):
            raise ValueError(f"historical scope mismatch for {f}")
        state = mod.C.State(P0)
        if state.conflict or set(state.bad) != {BAN}:
            raise ValueError(f"historical ban mismatch for {f}")
        roots = raw['roots']
        owners = [tuple(x) for x in raw['owners']]
        head = raw['head']
        book = mod.Book(raw['ecpp'], raw['pock'])
        mod.C.validate_forest(state, roots, owners, head, lambda q: q > 2 and certified(book,q))
        a = mod.C.Forest(state, roots, owners, head).lower()[0]
        b = mod.exact_leaf(P0, roots, owners, head)
        if min(a,b) <= B or [a.bit_length(),b.bit_length()] != [raw['compose_bits'],raw['leaf_bits']]:
            raise ValueError(f"historical recurrences disagree about accepted bound at {f}")
        found[f] = min(a,b).bit_length()
    return found


def replay(certificates):
    legal, raw_tail, tail = domain()
    historic_bits = replay_history()
    found = {}
    for path in certificates:
        name = path.stem
        if not name.isascii() or not name.isdecimal() or str(int(name)) != name:
            raise ValueError(f"invalid first-fiber filename: {path.name}")
        f = int(name)
        if f not in legal or f in HISTORICAL or f in found:
            raise ValueError(f"non-new or duplicate first fiber: {f}")
        raw = path.read_bytes().replace(b'\r\n', b'\n')
        rv = verify_summary(seed(f), raw.decode('ascii'), collect_open=False)
        if not rv.proved:
            raise ValueError(f"certificate did not close first fiber {f}")
        found[f] = {"sha256": sha256(raw).hexdigest(), "closedLeaves": rv.closed_leaves,
                    "operators": rv.operators}
    remainder = sorted(set(legal) - HISTORICAL - set(found))
    return {"key": [P,E], "pivot": Q, "monotoneRawTail": raw_tail, "monotoneEvenTail": tail, "legal": legal,
            "historical": sorted(HISTORICAL), "historicalBits": historic_bits, "new": sorted(found), "residual": remainder,
            "fullKey": not remainder, "certificates": found}


if __name__ == '__main__':
    print(json.dumps(replay(sorted((HERE/'Certificates').glob('*.tree'))), sort_keys=True, indent=2))
