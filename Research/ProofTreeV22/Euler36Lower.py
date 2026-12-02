"""Replay exact (3,6), h=102/108 Euler exponent slices, entirely offline.

Run from the checkout: python3 -I -S -B -X int_max_str_digits=0 Euler36Lower.py
The two digest-bound packets replay disjoint exact exponent layers at or below 225.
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
NEXT_SLICES = ((102,185), (108,185), (102,189), (108,189), (102,197), (108,197),
               (102,213), (108,213), (102,217), (108,217))
NEXT_LIMITS = (6581,1851,5452,1575,3831,1165,2049,682,1778,604)
PACKETS = (
    ('Euler36Lower.json', '0cbd77b630ea42ab351eb784ebc9006a301d2ce4eb75d770e611e4ae2527eb66',
     SLICES, LIMITS, '3x6.lower-euler', 47),
    ('Euler36Next.json', '0362dc0aa5b1a22249cd637b5e2f388dc70f237df8113ca8fa958cf5cffe0276',
     NEXT_SLICES, NEXT_LIMITS, '3x6.next-euler', 111),
)
CAPS = {102: 193, 108: 165}


def replay(path, digest, slices, limits, label, expected_new):
    if not __debug__:
        raise ValueError('assertions must be enabled')
    t = process_time()
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    assert len(raw) <= 4_000_000 and sha256(raw).hexdigest() == digest
    data = json.loads(raw)
    ledger = json.loads((HERE/'Results.json').read_bytes())['scoped_replays'][label]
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
    assert len(data['slices']) == len(slices)
    new_total = 0
    for rec, (h,a), limit in zip(data['slices'], slices, limits, strict=True):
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
        new = counts['tree'] + counts['scalar']
        new_total += new
        assert ledger['slices'].get(f'{h},{a}', [0]*4) == [len(census), new, counts['historical-fermat'], len(remaining)]
        print(f'h={h} alpha={a} cap={limit} candidates={len(census)} counts={counts} open={remaining} nodes={nodes}',flush=True)
    assert new_total == expected_new and set(ledger['slices']) <= {f'{h},{a}' for h,a in slices}
    print(f'PASS {label}: {new_total} exact newly checked pairs; CPU {process_time()-t:.3f}s')


if __name__=='__main__':
    if len(sys.argv) != 1:
        raise SystemExit('usage: Euler36Lower.py')
    all_slices = SLICES + NEXT_SLICES
    if len(set(all_slices)) != len(all_slices) or any(a > 225 for _,a in all_slices):
        raise ValueError('overlapping or unsupported Euler slice')
    for name, *args in PACKETS:
        replay(HERE/'Certificates'/name, *args)
