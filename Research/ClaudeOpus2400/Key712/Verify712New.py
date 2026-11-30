"""Independent verifier for the 4 new (7,12) exact-cell certificates in Research/ClaudeOpus2400/712/certs/:
  - 12,2,66|2   (closes parent prefix 12,2,66 completely together with PR #22 12,2,66|12: 59 -> 58 parents!)
  - 42,10,6|20
  - 42,10,12|20
  - 42,2,58|20

Replays every certificate with frozen Compose.Forest (a second independent recurrence is not implemented here),
verifies every named prime deterministically (<2^64 MR or ECPP replay), and recomputes the exact
updated residual domain Residual3.json from PR #22 Residual2.json (59 -> 58 parents, 308 -> 304 cells).

Usage: python -I -S -B -X int_max_str_digits=0 Verify712New.py
"""
import json
import sys
import time
from math import gcd, isqrt, prod
from pathlib import Path

sys.set_int_max_str_digits(0)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES = ROOT / 'Research'
FL712 = RES / 'FlashOvernight2400' / '712'
NB = RES / 'DualKeyBreakthrough2400' / 'A' / 'Next712'
CERTS = HERE / 'Certs'

sys.path.insert(0, str(FL712))
sys.path.insert(0, str(NB))
from Domain import space
from Local import A
import K712

C = A.C
B = 10 ** 2400


def verify_all():
    t0 = time.time()
    cells = space()
    res_frozen = json.loads((NB / 'Residual.json').read_bytes())['remaining']
    res2 = json.loads((FL712 / 'Residual2.json').read_bytes())
    rem = json.loads(json.dumps(res2['remaining']))

    base_ck = K712.prime_checker()
    cert_files = sorted(CERTS.glob('Accepted*.json'))
    assert len(cert_files) == 4, [p.name for p in cert_files]

    closed_new = []
    for pth in cert_files:
        c = json.loads(pth.read_bytes())
        tag, h = c['tag'], c['h']
        assert tag in cells and tag in rem and rem[tag] is not None
        assert h in rem[tag]['exponents'], (tag, h)
        piv = rem[tag]['pivot']
        expected_pk = cells[tag] + [(piv, h)]
        assert [list(x) for x in expected_pk] == c['prefix'], pth.name

        ecpp = c.get('ecpp', {})
        ck_new = A.cache(A.Recheck(ecpp, {}).prime)
        ck = lambda q: ck_new(q) if (q >= 2 ** 64 and str(q) in ecpp) else base_ck(q)

        bad = tuple(b for b in c.get('bad', []) if b != 19)
        s = C.State(expected_pk, absent=bad)
        assert not s.conflict
        roots = [int(x) for x in c['roots']]
        owners = [(int(q), int(z)) for q, z in c['owners']]
        head = int(c['head'])
        C.validate_forest(s, roots, owners, head, ck)
        lb = C.Forest(s, roots, owners, head).lower()[0]
        assert lb > B, (pth.name, len(str(lb)) - 1)
        fl = len(str(lb)) - 1
        assert lb.bit_length() == c['bound_bits'], pth.name

        rem[tag]['exponents'].remove(h)
        closed_new.append(dict(tag=tag, h=h, pivot=piv, floor=fl, bound_bits=lb.bit_length(),
                               roots=len(roots), owners=len(owners), ecpp=len(ecpp),
                               file=pth.name))
        print(f'PASS  (7,12) {tag}|{h}: floor={fl} > 2400 ({len(roots)} roots, {len(owners)} owners, {len(ecpp)} ECPP)', flush=True)

    # Check newly closed parent prefixes
    newly_closed_parents = [t for t, v in list(rem.items()) if v is not None and len(v['exponents']) == 0]
    assert newly_closed_parents == ['12,2,66'], newly_closed_parents
    for t in newly_closed_parents:
        del rem[t]

    cells_left = sum(1 if v is None else len(v['exponents']) for v in rem.values())
    assert len(rem) == 58 and cells_left == 304, (len(rem), cells_left)

    res3 = dict(
        status='NON_CLOSED',
        origin=514,
        parent_remaining=len(rem),
        parent_closed=514 - len(rem),
        newly_closed_parents=newly_closed_parents,
        net_new_exact_cells=len(closed_new),
        cells_remaining=cells_left,
        closed_new=closed_new,
        remaining=rem,
        seconds=round(time.time() - t0, 2),
    )
    (HERE / 'Residual3.json').write_text(json.dumps(res3, indent=2) + '\n', encoding='utf8')
    print(f'PASS  (7,12) residual updated: 59 -> {len(rem)} parents (closed 12,2,66), 308 -> {cells_left} cells ({res3["seconds"]}s)', flush=True)


if __name__ == '__main__':
    assert __debug__, 'run without -O'
    verify_all()
