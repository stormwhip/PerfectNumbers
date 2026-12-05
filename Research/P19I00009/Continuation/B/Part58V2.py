"""Cold exact h58 P2 high secondary complement, including transferred quadratic Q22."""
from argparse import ArgumentParser
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Narrow import initial,check,P,Q
from H58Lattice import run as lattice

CARRIER={10:[570,168],12:[0,0],24:[256,0,0,0],26:[96,0,0,0,0]}
PRICES=(28,30,32,34,36,38)
LATTICE=(22,)
RESIDUAL=[2,4,6,8,14,16,18,20]


def verify():
    assert __debug__
    _,_,q,es=initial(2);assert q==Q[2] and es==list(range(2,39,2))
    for b in sorted(set(CARRIER)|set(PRICES)|set(LATTICE)):
        z=lattice(b) if b in LATTICE else check(2,b,'hints' if b in CARRIER else 'primary')
        assert z['closed'] and z['scope']==[12,58,P,2,q,b]
        if b in CARRIER:
            assert z['interior']==z['free']==z['named']==0
            assert all(x['complete'] and x['open']==0 for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==CARRIER[b]
        if b==22:assert z['checked']==dict(bands=832,polynomials=832,trivial=0,root_candidates=0,divisors=0)
        print(json.dumps(z,sort_keys=True),flush=True)
    done=sorted(set(CARRIER)|set(PRICES)|set(LATTICE))
    assert sorted(set(es)-set(done))==RESIDUAL
    return dict(scope=[12,58,P,2],closed=False,secondary_owner=q,secondary_closed=done,secondary_remaining=RESIDUAL,
                whole_closed=False,prior_required='Cut58V10.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
