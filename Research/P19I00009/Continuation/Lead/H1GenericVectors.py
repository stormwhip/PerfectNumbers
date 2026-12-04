"""Exact T/3/5 lower bound with bounded negative-cost columns."""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import gcd
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'E')]
from H1Budget36 import run
from H1AbundanceBudget import costs
from H1ForcedGuard import guard



def price(P,fixed,bans,L,X,D,U,mins,gaps,J,A,ps,known,*,five_scale=5):
    # T enumeration remains exhaustive under the additional charge (checked below).
    # Pure 5 returns add only potential bases below max(L,K) from the exact sieve.
    K=five_scale
    assert 5<=L and 5<=K<=P.CAP and 5 in gaps
    H=gaps[5]; i5=2+tuple(gaps).index(5)
    p5=[K**(4*b) for b in range(H+1)]
    jv=[P.T**(4*j) for j in range(J+1)]; av=[L**(4*a) for a in range(A+1)]
    D3=lambda v:jv[v[0]]*av[v[1]]*p5[v[2]]
    base=P.possible_t_bases(P.outer_capacity(),P.D0)|P.square_residues(L,P.outer_capacity(),P.D0)
    # At u>=4 and c>0, u+1 is a multiple of 5. For j>0 the order
    # d>=3; u>=d-1, and c<=u/4. Then p>=T^j implies strict
    # p^(2u)>=T^(4j)L^(4a)K^(4c), proven by the product inequality below.
    for u in range(4,(P.B//X).bit_length()+1,2):
        a=P.val(u+1,3); c=P.val(u+1,5)
        if not c:continue
        assert P.T**(2*u-4)>=L**(4*a)*K**(4*c)
    # Pure returns: if p>=max(L,K), then u>=2(a+c) suffices.
    for u in range(2,(P.B//X).bit_length()+1,2):
        a=P.val(u+1,3); c=P.val(u+1,5)
        assert u>=2*(a+c)
    base|={p for p in ps if (p<L and p%3==1) or (K>5 and p<max(L,K) and p%5==1)
           or (K==5 and p<L and p%5==1)}
    C,charge=costs(P,fixed,mins); ok=guard(P,fixed,mins,bans,ps)
    G={(0,0,0):[(0,1)]}
    for p in sorted(base-fixed.keys()-mins.keys()-set(bans)-{2}):
        co=charge(p)
        if co>C:continue
        mx=U if gcd(p,D)==1 else P.B//X; col={}; mm=5**(H+1); d=p-1
        for w,j,a in P.columns(p,2,mx,gaps,(J,A),bans):
            e=P.val(w,p); zz=((pow(p,e+1,mm*d)-1)%(mm*d))//d
            b=P.val(zz,5); key=(j,a,b); z=w*w
            if z<min(D3(key),col.get(key,D3(key))) and ok(p,e):col[key]=z
        if not col:continue
        nxt={k:dict(v) for k,v in G.items()}
        for (j,a,b),z in col.items():
            for (q,t,s),rows in G.items():
                pos=(j+q,a+t,b+s)
                if j+q>J or a+t>A or b+s>H:continue
                ans=nxt.setdefault(pos,{})
                for r,k in rows:
                    if r+co>C:continue
                    v=z*k; c=r+co
                    if c not in ans or v<ans[c]:ans[c]=v
        G={}
        for v,m in nxt.items():
            t=None; L0=[]
            for c,w in sorted(m.items()):
                if t is None or w<t:t=w;L0.append((c,w))
            if L0:G[v]=L0
    out=min(w*F(path[-1][1],D3(q)*p5[v[i5]]) for q,path in G.items() for v,w in known.items()
            if q[0]+v[0]<=J and q[1]+v[1]<=A and q[2]+v[i5]<=H)
    return p5[H]*out

if __name__=='__main__':
    a=ArgumentParser(description=__doc__); a.add_argument('three',type=int); a.add_argument('five',type=int,nargs='+')
    a.add_argument('--cutoff',type=int,default=1103); a.add_argument('--check',action='store_true'); opts=a.parse_args()
    z=run(opts.cutoff,opts.five,height=opts.three,stronger=price)
    if opts.check:
        expected={1103:{30:2425},1801:{12:2407,16:2405}}
        assert opts.three==36 and opts.cutoff in expected and opts.five==list(expected[opts.cutoff])
        assert z['scope']==[18,1,36] and z['tail']==1350
        assert [(r['v5'],r['lower_floor'],r['closed']) for r in z['results']]==[
            (e,s,True) for e,s in expected[opts.cutoff].items()]
    import json
    print(json.dumps(z,sort_keys=True,separators=(',',':')),flush=True)
