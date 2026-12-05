"""Secondary exact chain on the 25 scoped open sources; no factor search at replay."""
import json
from math import gcd, prod
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CORE = run_path(str(HERE/'X2Replay.py'))
B, ROWS, HINTS, prime, sigma, val = (CORE[k] for k in ('B','ROWS','HINTS','prime','sigma','val'))
EXTRA = (269, 1609, 1877, 418751, 2672363, 6701)


def split(rows, remaining_depth, cuts, banned):
    X = prod(p**e for p,e in rows.items())
    O = prod(sigma(p,e) for p,e in rows.items())//2
    if any(O%p == 0 for p in banned) or any(val(O,p) > e for p,e in rows.items()):
        cuts.append('output')
        return True
    D = O//gcd(O,X)
    M = X*D
    if M > B:
        cuts.append('mass')
        return True
    sp = {}
    for p in (*HINTS,*EXTRA):
        if D%p:
            continue
        c = val(D,p)
        good = []
        for h in range(c+c%2, (B//M).bit_length()+c+1, 2):
            k = p**(h-c)
            if M*k > B:
                break
            s = sigma(p,h)
            if all(s%q for q in banned) and all(val(O,t)+val(s,t) <= e for t,e in rows.items()):
                good.append((h,k))
        if not good:
            cuts.append('empty_spectrum')
            return True
        sp[p] = good
    floor = M*prod(v[0][1] for v in sp.values())
    if floor > B:
        cuts.append('mandatory_product')
        return True
    if remaining_depth == 0 or not sp:
        return False
    p = max(sp)
    return all(split({**rows,p:h}, remaining_depth-1, cuts, banned)
               for h,k in sp[p] if floor//sp[p][0][1]*k <= B)


def replay():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    assert all(prime(p) for p in EXTRA)
    source = CORE['replay']()
    stored = json.loads((HERE/'X2Receipt.json').read_bytes())
    assert source == stored
    assert not source['orders']['83']['remaining_with_inherited_bans']
    assert not source['orders']['157']['remaining_with_inherited_bans']
    excluded, residual = [], []
    for r,e in source['orders']['67']['remaining_with_inherited_bans']:
        cuts = []
        if split({**ROWS,r:e}, 2, cuts, (5,7)):
            excluded.append([r,e,cuts])
        else:
            residual.append([r,e])
    return {'scope':source['scope'], 'remaining_order':67, 'bans':[5,7],
            'extra_known_prime_hints':list(EXTRA), 'nested_depth':2,
            'excluded':excluded, 'remaining':residual, 'whole_height_closed':not residual}


if __name__ == '__main__':
    import sys
    result = json.dumps(replay(), indent=2, sort_keys=True)+'\n'
    receipt = HERE/'X2NestedReceipt.json'
    if sys.argv[1:] == ['--write']:
        receipt.write_bytes(result.encode('ascii'))
    elif sys.argv[1:] == ['--check']:
        assert receipt.read_bytes() == result.encode('ascii')
    elif sys.argv[1:]:
        raise SystemExit('expected --write, --check, or no argument')
    print(result, end='')
