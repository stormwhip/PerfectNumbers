"""Test authenticated descendants of the surviving x4 simultaneous partition."""
import argparse,json,sys
from pathlib import Path
from functools import cache
from math import prod
HERE=Path(__file__).resolve().parent
A=HERE.parents[1]/'Continuation'/'A'; F=A.parent/'F'
sys.path[:0]=[str(HERE),str(A),str(F)]
import X4JointPrices as K
from X4TwelveAxis import FS
from ast import parse, literal_eval, Assign, Name
F=next(literal_eval(node.value) for node in parse((A/'X4LowTwo.py').read_text(encoding='utf-8')).body if isinstance(node,Assign) and any(isinstance(t,Name) and t.id=='F' for t in node.targets))
FA=F[331711]
W=554565081382566277
F1={6:(2318611,)}
from BigPrime import PrimeRegistry
from Close22 import exact_split
from H26 import E
from AnchorDelta import assess
P,Q=K.P,K.Q
FR=json.loads((HERE.parents[1]/'LocalFrontier.json').read_bytes())['refined_cells']['2,6']['nested']['scopes']['2,719850697,4']
J=FR['sextic_owner']['owner=2']['joint']

def work(selected,subdivide):
    rows,scope,hints=K.setup(); old=K.O.owner_registry(); local=K.registry((A/'X4TwelvePrimes.json',A/'X4TwelveSquarePrime.json'))
    bank={str(z[0][0]):z for fn in ('X4LowTwoChains.jsonl','X4Q2LowNewChains.jsonl','X4Q2U331711H10Chains.jsonl') for ln in (A/fn).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)}
    cert=PrimeRegistry(bank)
    @cache
    def ck(q):return old(q) or local(q) or (str(q) in bank and cert(q))
    K.O.owner_registry=lambda:ck
    assert K.R.C.sigma(K.B,6)%25439==0 and all(E.state(rows)[2]%q==0 and ck(q) for q in (P,Q))
    assert FR['remaining']==[6] and FR['sextic_owner']['open']==[2]
    assert set(map(tuple,selected))<=set(map(tuple,J['remaining']))
    out=[]
    for e,k in selected:
        s=scope+[P,e,Q,k];r={**rows,P:e,Q:k};hn=set(hints)
        for p,j,f in [(P,e,FA[e]),(Q,k,F[Q].get(k,()))]:
            assert K.R.C.sigma(p,j)%prod(f)==0 and all(ck(q) for q in f);hn.update(f)
        if e==10:
            # Historical 331711^10 split exhausts all W heights except six, independent of Q.
            t=FR['sextic_owner']['owner=2']['axes'][str(P)]['owner=10']
            assert int(t['owner'])==W and t['open']==[6] and W in FA[e]
            s+=[W,6];r[W]=6;assert K.R.C.sigma(W,6)%prod(F1[6])==0 and all(ck(q) for q in F1[6]);hn.update(F1[6])
        z=assess(r,s,tuple(sorted(hn)))
        if not z['closed'] and e==12 and subdivide:
            p=FS[-1];data=J['twelve_subaxes'][str(k)];assert data['owner']==p
            ax=exact_split(r,p,data['spectrum']);assert ax==data
            leaves=[assess({**r,p:j},s+[p,j],tuple(sorted(hn))) for j in ax['spectrum']]
            z=dict(scope=s,closed=all(z['closed'] for z in leaves),split=ax,leaves=leaves,remaining=[z['scope'] for z in leaves if not z['closed']])
        out.append(dict(height_pair=[e,k],**z));print(out[-1],flush=True,file=sys.stderr)
    return dict(scope=scope,results=out,excluded=[z['height_pair'] for z in out if z['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('pair',nargs='*');p.add_argument('--subdivide',action='store_true');a=p.parse_args()
    assert __debug__;pairs=[list(map(int,z.split(','))) for z in a.pair] or J['remaining']
    print(json.dumps(work(pairs,a.subdivide),sort_keys=True))
