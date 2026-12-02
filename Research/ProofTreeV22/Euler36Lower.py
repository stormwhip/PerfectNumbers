"""Replay exact (3,6), h=102/108 Euler exponent slices, entirely offline.

Run from the checkout: python3 -I -S -B -X int_max_str_digits=0 Euler36Lower.py
An optional positional argument overrides the location of the frozen JSON witness.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import process_time

HERE = Path(__file__).resolve().parent
REPO = next(p for p in (HERE, *HERE.parents) if (p/'Research/ProofTreeV22').is_dir())
HIST = 'Research/DualKeyBreakthrough2400/B/36'
ASTRA = 'Research/AstraFinalAfternoon2400/Three'
HISTORY = tuple(f'{HIST}/{f}.py' for f in ('HighTwo','Reserve256','TargetPrime','FermatJoint')) + tuple(
    f'{ASTRA}/{f}.py' for f in ('CleanPrice','Prices'))

P, B, BAN = 398581, 10**2400, (7, 11, 13, 19, 31)
SLICES = ((102,225), (102,221), (102,209), (108,225), (108,221), (108,209))
LIMITS = (1359,1551,2374,480,537,773)
CAPS = {102: 193, 108: 165}


def replay(path):
    if not __debug__:
        raise ValueError('assertions must be enabled')
    t = process_time()
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == '6b8780eb281a25aaa7ba68f7a96142077308eee28872e6b997c6eb1020042d61'
    data = json.loads(raw)
    ledger = json.loads((HERE/'Results.json').read_bytes())['scoped_replays']['3x6.lower-euler']
    assert ledger['replay'] == 'Euler36Lower.py'
    assert data['scope'] == {'key':[3,6], 'ordinary_prefix':[[3,6],[1093,2]],
                             'terminal_prime':P, 'ban':list(BAN), 'bound_digits':2400}
    assert set(data['historical_sha256']) == set(HISTORY)
    for name, digest in data['historical_sha256'].items():
        # Match source bytes modulo CRLF or LF checkout translation.
        assert sha256((REPO/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest() == digest
    sys.path[:0] = [str(REPO/'Research/ProofTreeV22'), str(REPO/HIST)]
    from Verify import verify_summary
    from HighTwo import K, get_context, price2, root, prime, prod, vp, sig, gcd
    from TargetPrime import discounts
    from FermatJoint import run as fermat_cap
    assert len(data['slices']) == len(SLICES)
    for rec, (h,a), limit in zip(data['slices'], SLICES, LIMITS, strict=True):
        assert (rec['h'],rec['alpha'],rec['base_cap']) == (h,a,limit)
        rows = ((3,6),(1093,2),(P,h))
        fx,odd,X,S,D,_ = get_context(rows)
        assert odd == 0 and S%2 == 1 and vp(S,P) == 1
        V, E = price2(rows,P)
        C = K(P,h-1,X)
        assert not E and V == X*P**(2*(h-1)) and C == 132861
        # Ordinary-row price after removing the whole Euler component:
        # N >= V*q**a/P**(2*u), where u=v_P(sigma(q**a)). For admissible a,
        # the Hensel bound P**u <= C*q gives the finite cutoff below.
        assert a>=5 and a%4==1
        rhs = B*C*C
        assert root(rhs//V,a-2) == limit and V*limit**(a-2)<=rhs<V*(limit+1)**(a-2)
        census=[]
        for q in range(5,limit+1,4):
            if q in fx or q in BAN or gcd((q+1)//2,prod(BAN))!=1 or not prime(q):
                continue
            qa=q**a
            # The ordinary prefix sigma is odd. Euler q≡a≡1 (mod 4)
            # gives exactly one factor of 2 in its sigma: a+1 ≡ 2 (mod 4)
            # terms, each 1 mod 4.  Thus S*z divides N with no extra 2.
            sigma=sig(q,a)
            assert sigma%4==2 and sigma%q==1
            z=sigma//2
            if gcd(z,prod(BAN))!=1 or any(vp(z,p)+vp(S,p)>e for p,e in fx.items()):
                continue
            if S*z%q**(a+1)==0: continue
            u=vp(z,P)
            assert 0<=u<=h-1
            if V*qa>B*P**(2*u): continue
            fixed=X*qa
            if fixed*(S*z//gcd(S*z,fixed))>B: continue
            census.append(q)
        assert census == [item['q'] for item in rec['pairs']]
        nodes=0; counts={'tree':0,'scalar':0,'historical-fermat':0,'open':0}; remaining=[]
        for item in rec['pairs']:
            q,kind=item['q'],item['kind']; counts[kind]+=1
            if kind=='open':
                remaining.append(q)
            elif kind=='scalar':
                # The Euler row itself has q-free sigma and the fixed
                # ordinary rows contribute no q: all a units come from
                # distinct as-yet-unassigned ordinary rows.
                assert S%q
                w,U=discounts(q,a,h)
                assert (w,U.numerator,U.denominator) == (item['weight'],int(item['discount_num']),int(item['discount_den']))
                assert X*q**((w+1)*a)*U.denominator>B*U.numerator
            elif kind=='historical-fermat':
                assert q==5 and item['cap']==CAPS[h]==fermat_cap(h)<a
            else:
                assert kind=='tree'
                seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in (*rows,(q,a)))+''.join(f'ban {p}\n' for p in BAN)
                tree='\n'.join(item['preorder'])+'\n'
                assert item['preorder'][0]=='V22CERT1' and sha256(tree.encode('ascii')).hexdigest()==item['sha256']
                proof=verify_summary(seed,tree,collect_open=False)
                assert proof.proved and proof.open_leaves==0
                nodes+=sum(proof.operators.values())
        assert counts==rec['counts'] and remaining==rec['open_bases'] and nodes==rec['tree_nodes']
        if a in (221, 225):
            assert ledger['slices'][f'{h},{a}'] == [len(census), counts['tree'] + counts['scalar'],
                                                    counts['historical-fermat'], len(remaining)]
        else:
            assert a == 209 and not census
        print(f'h={h} alpha={a} cap={limit} candidates={len(census)} counts={counts} open={remaining} nodes={nodes}',flush=True)
    print(f'PASS; CPU {process_time()-t:.3f}s')


if __name__=='__main__':
    if len(sys.argv) > 2:
        raise SystemExit('usage: Euler36Lower.py [witness.json]')
    replay(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'Certificates/Euler36Lower.json')
