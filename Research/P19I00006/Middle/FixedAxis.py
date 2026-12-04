"""Discovery: re-root a known forest at a compulsory exact satellite.

Writes only sibling Small/Work, in files specific to this exact `(t,p,e)`.
For proving a discovered case, use separately reconstructed exact hypotheses.
"""
import argparse
from fractions import Fraction
from math import prod, log10
import json
from pathlib import Path
import sys

H = Path(__file__).resolve().parent
W = H.parent/'Small'/'Work'
R = H.parents[1]
sys.path[:0] = [str(H.parent/'Small'),str(R/'Nov25/Compose')]
from Grow import sigma, minimum, Q, C, prime64


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('t',type=int)
    ap.add_argument('p',type=int)
    ap.add_argument('e',type=int,nargs='+')
    args=ap.parse_args()
    t,p=args.t,args.p
    book=json.loads((W/f'{t}.grow.json').read_bytes())
    assert p in book['roots']
    certs={int(q) for q in (*book['ec'],*book['pock'])}
    bmax=10**2400
    for e in args.e:
        rows=[(19,18),(Q,t),(p,e)]
        a=C.State(rows)
        if a.conflict or a.base>bmax:
            print(t,p,e,'immediate conflict/size',flush=True)
            continue
        roots=sorted({q for q in (set(book['roots'])|{q for q,u in book['edges']})-set(a.rows) if a.D%q==0})
        adj={q:u for q,u in book['edges'] if q not in roots and q not in a.rows and u not in a.rows}
        for q in list(adj):
            v=q
            while v in adj:
                v=adj[v]
            if v not in roots:
                adj.pop(q,None)
        J=prod(Fraction(sigma(z,h),z**h) for z,h in rows)*prod(Fraction(sigma(z,(m:=minimum(z,C.valuation(a.D,z),a.fixed_euler))),z**m) for z in roots)
        if J>2:
            print(t,p,e,'overabundance',flush=True)
            continue
        bans=[z for z in range(3,170,2) if prime64(z) and z not in a.rows and a.D%z and J*Fraction(sigma(z,(m:=minimum(z,1,a.fixed_euler))),z**m)>2]
        while True:
            doomed={z for z,u in adj.items() if z in bans or (u not in roots and u not in adj)}
            if not doomed:
                break
            for z in doomed:
                del adj[z]
        s=C.State(rows,absent=bans)
        assert not s.conflict
        f=C.Forest(s,roots,list(adj.items()),book['head'],record=True)
        l,m=f.lower()
        print(t,p,e,'mass',round(log10(l),5),'roots',len(roots),'edges',len(adj),flush=True)
        tag=f'{t}.axis{p}.{e}'
        retained=[(z,k,rr) for z,k,rr in f.witness(m) if rr>10**10]
        (W/f'{tag}.json').write_text(json.dumps(dict(t=t,axis=p,e=e,roots=roots,edges=sorted(adj.items()),bad=bans,head=book['head'],ec=book['ec'],pock=book['pock'],witness=retained))+'\n',encoding='ascii')
        for z,k,rr in retained:
            f=H.parents[2]/'.v22-local'/'p19-screen'/f'phi{z}-{k}.ecm'
            if not f.exists():
                f.write_text(str(rr)+'\n',encoding='ascii')


if __name__=='__main__':
    main()
