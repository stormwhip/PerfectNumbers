"""Offline verifier for the FlashOvernight2400 (7,12) packet.

Replays every accepted exact exclusion with the frozen Compose integer forest, verifies each
named prime deterministically (<2^64 or ECPP/Pocklington certificate), re-derives the residual
domain of the 514 true (7,12) parent prefixes and checks Residual2.json.

Run:
  python -I -S -B -X int_max_str_digits=0 Verify712.py
  python -I -S -B -X int_max_str_digits=0 Verify712.py --write
"""
import sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
NB = R / 'DualKeyBreakthrough2400/A/Next712'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(NB))

from Domain import space
from Local import A
import VerifyForest

C = A.C
B = 10 ** 2400
RESIDUAL = NB / 'Residual.json'
OUT = HERE / 'Residual2.json'


def load_certs():
    return [json.loads(p.read_bytes()) for p in sorted((HERE / 'certs').glob('accepted_*.json'))]


def checker(ecpp):
    import K712
    base = K712.prime_checker()
    new = A.cache(A.Recheck(ecpp, {}).prime)

    def ck(p):
        assert type(p) is int and p > 2
        if p >= 2 ** 64 and str(p) in ecpp:
            return new(p)
        return base(p)
    return ck


def expected_prefix(tag, h):
    cells = space()
    assert tag in cells, tag
    P = cells[tag]
    res = json.loads(RESIDUAL.read_bytes())['remaining']
    assert tag in res, ('tag not in frozen residual', tag)
    if h is None:
        assert res[tag] is None, ('frozen row has a pivot domain', tag)
        return P
    assert res[tag] is not None and h in res[tag]['exponents'], ('h not in frozen domain', tag, h)
    return P + [(res[tag]['pivot'], h)]


def replay(cert):
    tag, h = cert['tag'], cert.get('h')
    P = expected_prefix(tag, h)
    assert [[int(p), int(e)] for p, e in P] == cert['prefix'], ('prefix mismatch', tag, h)
    bad = tuple(b for b in cert.get('bad', []) if b != 19)
    s = C.State(P, absent=bad)
    assert not s.conflict and s.bad == (19,) + bad, ('bad set mismatch', tag, h)
    ck = checker(cert['ecpp'])
    roots = list(cert['roots'])
    owners = [tuple(e) for e in cert['owners']]
    C.validate_forest(s, roots, owners, cert['head'], ck)
    lb = C.Forest(s, roots, owners, cert['head']).lower()[0]
    assert lb > B, ('not strictly above B', tag, h, lb.bit_length())
    assert lb.bit_length() == cert['bound_bits'], ('recorded bound bits mismatch', tag, h)
    return tag, h, lb


def residuals(certs):
    old = json.loads(RESIDUAL.read_bytes())
    dur = {}
    closed = {}
    for tag, v in old['remaining'].items():
        dur[tag] = None if v is None else set(v['exponents'])
        closed[tag] = []
    for tag, h, lb in certs:
        assert tag in dur, ('unknown tag', tag)
        if h is None:
            assert dur[tag] != 'closed', ('row already closed', tag)
            assert not closed[tag], ('mixed whole-row and cell certificates', tag)
            closed[tag].append(None)
            dur[tag] = 'closed'
        else:
            assert isinstance(dur[tag], set), ('row already closed', tag)
            assert h in dur[tag], ('cell not in residual', tag, h)
            dur[tag].discard(h)
            closed[tag].append(h)
            if not dur[tag]:
                dur[tag] = 'closed'
    remaining = {}
    for tag, v in dur.items():
        if v == 'closed':
            continue
        if v is None:
            remaining[tag] = None
        else:
            remaining[tag] = {'pivot': old['remaining'][tag]['pivot'], 'exponents': sorted(v)}
    out = dict(status='PROVED_FULL_KEY' if not remaining else 'NON_CLOSED',
               origin=old['origin'],
               parent_remaining=len(remaining),
               parent_closed=sum(1 for tag in dur if dur[tag] == 'closed'),
               net_new_exact_cells=len(certs),
               frozen_files=old['files'],
               new_files=[p.name for p in sorted((HERE / 'certs').glob('accepted_*.json'))],
               closed={tag: v for tag, v in closed.items() if v},
               remaining=remaining)
    return out


def main():
    assert __debug__
    certs = load_certs()
    assert certs, 'no accepted certificates'
    seen = set()
    results = []
    for cert in certs:
        tag, h, lb = replay(cert)
        assert (tag, h) not in seen, ('duplicate certificate', tag, h)
        seen.add((tag, h))
        results.append((tag, h, lb))
        print('PASS %-10s %-5s bound digits %d' % (tag, h, cert['bound_digits']), flush=True)
    out = residuals(results)
    total = sum(1 for tag, h, _ in results)
    old = json.loads(RESIDUAL.read_bytes())['remaining']
    stats = {}
    for tag, v in out['closed'].items():
        dom = old[tag]
        dom_n = 1 if dom is None else len(dom['exponents'])
        stats[tag] = '%d/%d' % (len(v), dom_n)
    print('certificates', len(results), 'exact cells', total,
          'parents remaining', out['parent_remaining'], 'status', out['status'], flush=True)
    print('closed cells per parent (closed/total):', stats, flush=True)
    if '--write' in sys.argv:
        OUT.write_text(json.dumps(out, indent=1) + '\n')
        print('wrote', OUT, flush=True)
    else:
        assert OUT.exists(), 'Residual2.json missing'
        have = json.loads(OUT.read_bytes())
        assert have == out, ('Residual2 mismatch',
                             {k: (have.get(k), out.get(k)) for k in set(have) | set(out)
                              if have.get(k) != out.get(k)})
        print('RESIDUAL2 MATCH', flush=True)
    print('VERIFY712 PASS', flush=True)


if __name__ == '__main__':
    main()
