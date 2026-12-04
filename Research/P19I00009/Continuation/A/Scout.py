"""Bounded exact forced-owner split at original anchor2 x24 or x26."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import H,V,local_seed,registry,replay_bans,seed,sigma,split
from TerminalPrice import T,admissible_ratio
from PriceSpeed import small_rows
from math import gcd,prod

OWNERS={4:23280019128724694477380389391,8:1314825435597615274913540679176170005577,
        24:23280019128724694477380389391,26:1314825435597615274913540679176170005577}


def last26():
    p,s,B,st,a=problem(26)
    e,st,a=next(z for z in split(B,st,a,p) if z[0]==4); assert e==4
    reg=registry();q=719850697
    S=next(t for t,f in st.exact if t>10**70 and f==6)
    hints=set(FIXED[26])|set(T.O.primes(3000))|set(OUTPUT[26][4])
    named={r:T.R.C.valuation(a.d,r) for r in hints if a.d%r==0}
    assert all(reg(r) for r in named)
    U=a.d//prod(r**c for r,c in named.items())
    blocks=[(d,gcd(U,Z)) for d,Z in ((27,q**18+q**9+1),(5,sigma(p,e)),(7,sigma(S,6)))]
    assert prod(z for _,z in blocks)==U
    assert all(z>1 and gcd(z,d)==1 for d,z in blocks)
    assert all(gcd(z,w)==1 for i,(_,z) in enumerate(blocks) for _,w in blocks[i+1:])
    return s+f'exact {p} {e}\n', B,st,a,named,blocks


def x24_data(height):
    assert height in {2,6}
    p,s,B,st,a=problem(24)
    e,st,a=next(z for z in split(B,st,a,p) if z[0]==height); assert e==height
    reg=registry();q=719850697
    S=next(t for t,f in st.exact if t>10**70 and f==6)
    square_factors=(3,44558947,1499871706587055654567639,2703064314151380546266527)
    assert sigma(p,2)==prod(square_factors) and all(reg(r) for r in square_factors)
    hints=set(FIXED[24])|set(T.O.primes(3000))|set(OUTPUT[24].get(e,()))
    if e==2:hints.update(square_factors)
    named={r:T.R.C.valuation(a.d,r) for r in hints if a.d%r==0}
    assert all(reg(r) for r in named)
    U=a.d//prod(r**c for r,c in named.items())
    blocks=[(d,gcd(U,Z)) for d,Z in ((25,sigma(q,24)//sigma(q,4)),(e+1,sigma(p,e)),(7,sigma(S,6)))]
    blocks=[(d,Z) for d,Z in blocks if Z>1]
    assert prod(z for _,z in blocks)==U
    assert all(gcd(z,d)==1 for d,z in blocks)
    assert all(gcd(z,w)==1 for i,(_,z) in enumerate(blocks) for _,w in blocks[i+1:])
    return s+f'exact {p} {e}\n', B,st,a,named,blocks


FIXED={24:(181,499,15901,38167,38239,418699,11,911,1151,OWNERS[24],251,1801),
       26:(181,499,15901,38167,38239,418699,9163816273,18848953,919,1037404171,OWNERS[26],379,79888033,35138054071)}
OUTPUT={24:{2:(3,),4:(5,)},26:{1:(2,359,2119157,24923,43182706001,802916437042261),2:(3,7),4:(11,),6:(29,617)}}
FIXED[4]=tuple(p for p in FIXED[24] if p not in (251,1801))
FIXED[8]=tuple(p for p in FIXED[26] if p not in (379,79888033,35138054071))
OUTPUT[4]=OUTPUT[24]|{2:(3,44558947,1499871706587055654567639,2703064314151380546266527)}
OUTPUT[8]=OUTPUT[26]


def problem(h):
    assert __debug__ and replay_bans()['whole_h6_forbids']==5
    p=OWNERS[h]; reg=registry(); s=local_seed(seed(2,h))
    B,st=V._seed(s,reg); a=V._arithmetic(st)
    assert reg(p) and a.d%p==0
    assert [2,719850697,h] in json.loads((H/'Coverage.json').read_bytes())['h6_triples_remaining']
    return p,s,B,st,a


def compute(h,selected):
    p,s,B,st,a=problem(h)
    out={}; spectrum=[]
    reg=registry(); old,oldreg,small,high=T.ratio,T.O.owner_registry,T.small_rows,T.high
    T.O.owner_registry=registry
    try:
        for e,ch,c in split(B,st,a,p):
            spectrum.append(e)
            if selected and e not in selected:continue
            hs=tuple(q for q in set(FIXED[h])|set(OUTPUT[h].get(e,())) if c.d%q==0)
            assert all(reg(q) for q in hs)
            rows=dict(ch.exact)
            ts=tuple(q for q,j in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**j)
            known={q for q in set(hs)|set(T.O.primes(3000)) if c.d%q==0}
            U=c.d//prod(q**T.R.C.valuation(c.d,q) for q in known)
            Z=[gcd(U,sigma(q,f)) for q,f in ch.exact]
            # Conflicting fixed outputs only disable the faster cap.
            cap=B//(c.x*(c.d//max(Z))) if prod(Z)==U and all(gcd(u,v)==1 for i,u in enumerate(Z) for v in Z[i+1:]) else B//c.x
            def net(q,j,ts,gs,rows,y):
                if q not in known:
                    paid=T.R.C.valuation(c.d,q)
                    if j<paid or c.x*(c.d//q**paid)*q**j>B:return None
                return admissible_ratio(q,j,ts,gs,rows,y)
            T.ratio=net
            T.small_rows=lambda ts,gs,j,C:small_rows(T,ts,gs,j,min(C,cap))
            T.high=lambda q,g,C,d,eu:high(q,g,min(C,cap),d,eu)
            result=T.cost(rows,ts,hints=hs)
            z={'live':True,'closed':False} if result is None else dict(floors=[len(str(int(t)))-1 for t in result[:2]],closed=min(result[:2])>B)
            out[str(e)]=z; print(e,z,flush=True,file=sys.stderr)
    finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,oldreg,small,high
    return dict(scope=[2,6,2,719850697,h],owner=p,live=spectrum,results=out,
                open=[e for e in spectrum if not out.get(str(e),{}).get('closed')])

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('x',type=int,choices=tuple(OWNERS))
    cli.add_argument('height',type=int,nargs='*');cli.add_argument('--check',action='store_true');a=cli.parse_args()
    z=compute(a.x,a.height)
    if a.check:
        assert not a.height
        assert z==json.loads(Path(__file__).with_name(f'X{a.x}SplitReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
