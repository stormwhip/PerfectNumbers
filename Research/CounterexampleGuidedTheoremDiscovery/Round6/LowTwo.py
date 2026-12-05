"""Cold autonomous local absence and optional dual forest replay for (7,24):2."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Round4'))
from LowSeven import B, C, PIVOTS, Q, child_domain, over_two, replay, val
from Batch7ScalingReplay import PrimeRegistry, exact_absence_bound, unique

P = PIVOTS[2]
FIRST = [(7, 24), (Q, 2)]
BASE = (19,)
SMALL = (3, 5, 11, 13, 17, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73)


def derive(rows, inherited=BASE):
    """From exact prefix: lower valuation bounds, abundance conflict, absence."""
    st = C.State(rows, absent=tuple(inherited[1:]))
    fixed = dict(rows)
    assert len(fixed) == len(rows) and inherited[0] == 19
    assert all(C.pc.prime64(p) for p in SMALL)
    forced = {p: val(st.S, p) for p in SMALL if p not in fixed and st.S % p == 0}

    def lower(p, e):
        if st.fixed_euler or p % 4 == 3:
            return e + e % 2
        return e if e % 2 == 0 or e % 4 == 1 else e + 1

    fixed_lower = [(p, min(e, 24)) for p, e in rows]
    support = fixed_lower + [(p, min(lower(p, e), 24)) for p, e in forced.items()]
    if st.conflict or st.base > B:
        return inherited, {'reason':'exact_conflict'}
    if over_two(support):
        return inherited, {'reason':'abundance','support':support}
    bans = list(inherited)
    proofs = {}
    for p in SMALL:
        if p in fixed or p in forced or p in bans:
            continue
        hypothesis = support + [(p, lower(p, 1))]
        if over_two(hypothesis):
            bans.append(p)
            proofs[p] = hypothesis
    return tuple(bans), {'reason':None,'absence':proofs}


def inventory():
    old = replay(True)[2]
    ds, tail = child_domain(FIRST, BASE, P)
    assert list(map(int, ds)) == old['old'] and tail == old['bare_tail']
    return old, ds, tail


def verify(path=None):
    assert __debug__
    sys.set_int_max_str_digits(0)
    old, ds, tail = inventory()
    raw = path.read_bytes() if path else b''
    packet = json.loads(raw, object_pairs_hook=unique) if path else {'key':[7,24], 'first':2, 'cases':{}, 'ecpp':{}}
    assert set(packet) == {'key','first','cases','ecpp'} and packet['key'] == [7,24] and packet['first'] == 2
    assert packet['cases'].keys() <= set(map(str,old['open']))
    book = packet['ecpp']
    assert type(book) is dict and len(book) <= 10000
    subjects = set()

    def prime(q):
        assert type(q) is int and q > 2
        if q < 2**64:
            return C.pc.prime64(q)
        if q not in subjects:
            assert PrimeRegistry({str(q):book[str(q)]})(q)
            subjects.add(q)
        return True

    def walk(rows, node, inherited, depth=0):
        assert depth <= 5 and type(node) is dict
        bans, local = derive(rows, inherited)
        if local['reason']:
            assert not node
            return {'closed':True, 'local':local}
        if not node:
            return {'closed':False, 'bans':bans, 'local':local}
        state = C.State(rows, absent=bans[1:])
        assert not state.conflict and state.bad == bans
        if set(node) == {'pivot','cases'}:
            q, cases = node['pivot'], node['cases']
            assert q not in state.rows and q not in bans and state.D % q == 0 and prime(q)
            original, t = child_domain(rows, inherited, q)
            narrowed, u = child_domain(rows, bans, q)
            assert t == u and narrowed.keys() <= original.keys() and cases.keys() <= narrowed.keys()
            result = {h:walk(rr, cases.get(h,{}), bans, depth+1) for h,rr in narrowed.items()}
            remaining = [int(h) for h,x in result.items() if not x['closed']]
            return {'closed':not remaining, 'bans':bans, 'local':local, 'pivot':q, 'bare_tail':t,
                    'original_domain':list(map(int,original)), 'narrowed_domain':list(map(int,narrowed)),
                    'absence_closed':sorted(map(int,original.keys()-narrowed.keys())), 'remaining':remaining,
                    'closed_children':{h:x for h,x in result.items() if x['closed'] or 'pivot' in x}}
        assert set(node) == {'roots','owners','head'}
        rt, ed, head = (node[k] for k in ('roots','owners','head'))
        assert type(rt) is list and type(ed) is list and all(type(e) is list and len(e)==2 for e in ed)
        C.validate_forest(state, rt, ed, head, prime)
        a = C.Forest(state, rt, ed, head).lower()[0]
        b = exact_absence_bound(rows, rt, ed, head, bans, B)
        assert a == b and a > B
        return {'closed':True,'bans':bans,'local':local,'floor':len(str(a))-1,'roots':len(rt),'owners':len(ed)}

    results = {str(g):walk(ds[str(g)], packet['cases'].get(str(g),{}), BASE) for g in old['open']}
    assert set(map(str,subjects)) == book.keys()
    added = [int(g) for g,x in results.items() if x['closed']]
    remaining = sorted(set(old['open'])-set(added))
    return {'key':[7,24],'first':2,'pivot':P,'original_domain':old['old'],'bare_tail':tail,
            'inherited_closed':old['closed'],'new_closed':added,'remaining':remaining,'cases':results,
            'first_closed':not remaining,'key_closed':False,'shards_claimed':0,
            'sha256':sha256(raw).hexdigest() if path else None}


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('packet',type=Path,nargs='?')
    a.add_argument('--local-only',action='store_true',help='derive arithmetic support without reading any proof artifact')
    args = a.parse_args()
    if args.local_only:
        if args.packet: a.error('--local-only does not accept a packet')
        assert __debug__
        ds, tail = child_domain(FIRST, BASE, P)
        print(json.dumps({'key':[7,24],'first':2,'pivot':P,'bare_tail':tail,
                          'original_domain':list(map(int,ds)), 'arithmetic':{g:derive(rows) for g,rows in ds.items()}},indent=2))
    else:
        print(json.dumps(verify(args.packet),indent=2))
