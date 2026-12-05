"""Scoped low anchor-22 partitions, using exact paid owner costs and geometry."""
import argparse
from functools import cache
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import H,V,local_seed,registry,replay_bans,seed,sigma,split
from TerminalPrice import T,admissible_ratio
from PriceSpeed import small_rows
from D2 import geometry
from Carrier import scan
from Fresh import screen as screen_fresh

FACTORS={2:(37,61),4:(11,31,14621),6:(43,256128979),8:(19,37,61,567332587)}
SOURCE={2:{2:(3,13,97),6:(52379047267,),8:(3,3,13,19,97,903870199),
           10:(199,859,4242586390571),12:(187123,14421466756460791),
           20:(3,13,97,127,52379047267),26:(3,3,3,13,19,97,163,379,36714817,381673,52657005100213,903870199),
           28:(12703,37991,59503651,129924628343),32:(3,13,97,199,859,991,151009,737353,4242586390571,565834574449,25147,318781)},
        4:{1:(2,3,2437),2:(13,16445251),4:(5,9716251,940739291),
           6:(127,6802951,11308138092116251),8:(13,271,16445251,78752341,457751418995053),
           10:(23,67,23365375220947,12400096849891529781040193),
           12:(53,131,9480641,3672737693,394802460668903746288754804647),18:(119131,),
           20:(13,16445251,127,6802951,11308138092116251,23642945574913671553,4036394803097954761045202975257),
           22:(47,30637,3327043,10466657),26:(13,271,16445251,78752341,457751418995053,109)},
        6:{2:(3,19,16578817,69420709),4:(31,181,5600561,136950327235994577062971),
           6:(7,13615986314763135353,2962137165274913664610711364891),
           8:(3,3,19,109,16578817,127819,69420709,6754747847199670875977765755325018033043097),10:(23,30977),14:(3,19,31,181)},
        8:{2:(3,13,61,67,67,30139178647),4:(292241,354494722708622776121007123481),
           6:(43,911,851215545602795530287659026942065365316984980969),
           8:(3,3,13,19,61,67,67,613,31159514053,17206741,30139178647,1779925194208237918424989074841),10:(1123,)}}


@cache
def problem(x):
    assert __debug__ and replay_bans()['whole_h6_forbids']==5
    p=FACTORS[x][-1]; reg=registry(); s=local_seed(seed(22,x));B,st=V._seed(s,reg);a=V._arithmetic(st)
    assert a.d%p==0 and prod(FACTORS[x])==sigma(47,x) and all(reg(r) for r in FACTORS[x])
    if x in (2,4):
        from fractions import Fraction
        support={2:{3,13,37,43,61},4:{3,11,13,31,43,14621}}[x]
        assert all(a.d%r==0 and reg(r) for r in support)
        def abundance(extra):
            S=support|extra.keys()
            return min(Fraction(a.sigma,a.x)*prod(Fraction(sigma(r,e),r**e) for r in S
                         for e in (max(extra.get(r,1),1 if q==r else 2),))
                       for q in (None,*(r for r in sorted(S) if r%4==1)))
        banned={2:(7,),4:(7,17,23,29)}[x]
        assert all(abundance({r:1})>2 for r in banned)
        if x==4:
            assert abundance({3:4})>2 and T.R.C.valuation(a.sigma,3)==1
            s+='exact 3 2\n'
        s+=''.join(f'ban {r}\n' for r in banned)
        _,st=V._seed(s,reg);a=V._arithmetic(st)
    assert [22,47,x] in json.loads((H/'Coverage.json').read_bytes())['h6_triples_remaining']
    return p,s,B,st,a


def data(x,h,refine=False):
    p,s,B,st,a=problem(x);reg=registry()
    e,st,a=next(row for row in split(B,st,a,p) if row[0]==h);assert e==h
    hs=SOURCE[x].get(h,()); assert sigma(p,h)%prod(hs)==0 and all(reg(r) for r in hs)
    if (x,h) in {(2,2),(2,6),(2,8),(2,10),(2,12),(2,26),(2,32),
                  (4,2),(4,6),(4,8),(4,10),(4,12),(4,20),
                  (6,2),(6,4),(6,6),(6,8),(8,2),(8,4),(8,6),(8,8)}:assert sigma(p,h)==prod(hs)
    cand=set(FACTORS[x])|set(hs)|set(T.O.primes(3000)); named={r:T.R.C.valuation(a.d,r) for r in cand if a.d%r==0}
    assert all(reg(r) for r in named)
    D=a.d//prod(r**c for r,c in named.items());blocks=[]
    for q,e in st.exact:
        if refine and e%2:raise ValueError('geometry only for unfixed Euler')
        if refine and q==p and e==8:
            choices=((3,sigma(q,2)),(9,q**6+q**3+1))
        elif refine and q==p and e==14:
            choices=((3,sigma(q,2)),(5,sigma(q,4)),(15,q**8-q**7+q**5-q**4+q**3-q+1))
            assert prod(z for _,z in choices)==sigma(q,e)
        elif refine and q==p and e==26:
            choices=((3,sigma(q,2)),(9,q**6+q**3+1),(27,q**18+q**9+1))
            assert prod(z for _,z in choices)==sigma(q,e)
        else: choices=((e+1,sigma(q,e)),)
        for j,z in choices:
            Z=gcd(z,D)
            if Z>1:blocks.append((j,Z))
    assert prod(Z for _,Z in blocks)==D and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return s+f'exact {p} {h}\n',B,st,a,named,blocks


def run(x,selected):
    p,_,B,st,a=problem(x);spectrum=[];out={}
    for e,ch,c in split(B,st,a,p):
        spectrum.append(e)
        if selected and e not in selected:continue
        if x==4 and c.sigma%27==0 and c.d%7==0:
            from BanCost import theorem
            assert theorem()
            out[str(e)]=dict(closed=True,local_banned_owner=7,output_v3=T.R.C.valuation(c.sigma,3))
            continue
        try: _,_,_,_,named,blocks=data(x,e)
        except AssertionError:
            out[str(e)]={'closed':False,'status':'decomposition guard'};continue
        rows=dict(ch.exact)
        ts=tuple(q for q,h in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**h)
        cap=B//(c.x*(c.d//max(Z for _,Z in blocks)))
        def net(q,e,ts,gs,rows,out):
            if q not in named:
                v=T.R.C.valuation(c.d,q)
                if e<v or c.x*(c.d//q**v)*q**e>B:return None
            return admissible_ratio(q,e,ts,gs,rows,out)
        old,reg,small,high=T.ratio,T.O.owner_registry,T.small_rows,T.high
        T.ratio,T.O.owner_registry=net,registry
        T.small_rows=lambda ts,gs,e,C:small_rows(T,ts,gs,e,min(cap,C))
        T.high=lambda q,g,C,d,eu:high(q,g,min(cap,C),d,eu)
        try:r=T.cost(rows,ts,hints=tuple(named))
        finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,small,high
        if r is None:
            impossible=sorted(q for q in named if not any(split(B,ch,c,q)))
            z=dict(closed=bool(impossible),impossible_owners=impossible)
        else:z=dict(closed=min(r[:2])>B,floors=[len(str(int(q)))-1 for q in r[:2]])
        out[str(e)]=z;print(e,z,flush=True,file=sys.stderr)
    return dict(scope=[2,6,22,47,x],owner=p,live=spectrum,results=out,
                open=[h for h in spectrum if not out.get(str(h),{}).get('closed')])


def crt(x,h,class_cap,limit):
    _,B,st,c,named,blocks=data(x,h,True)
    assert all(gcd(k,Z)==1 and k in (3,5,7,9,11,13,15,17,19,23,27) for k,Z in blocks)
    ts=tuple(p for p,e in st.exact if p>(B//c.x).bit_length()+1 and c.sigma%p**e)
    z,bounds=geometry(B,dict(st.exact),c,ts,named,blocks)
    fresh=screen_fresh(ts,dict(st.exact),c.d,bounds[0],z['fresh_order_pairs']) if z['counts']['ordinary_placement'][0] else None
    bad_fresh=bool(fresh and any(fresh[k] for k in ('unresolved','match','guard')))
    ready=not (z['interior'] or z['counts']['named_placement'] or bad_fresh); scans=[]
    if ready:
        for j,(k,Z) in enumerate(blocks):
            scans.append(scan(ts,k,Z,bounds[j+1],z['merged'][j],1_000_001,limit,class_cap,
                              z['geometry_order_pairs'][j],False,True))
    return dict(scope=[2,6,22,47,x,FACTORS[x][-1],h],geometry_counts=z['counts'],fresh=fresh,ready=ready,scans=scans,
                closed=ready and all(not (r['guarded'] or r['oversize'] or r['divisors']) for r in scans))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('x',type=int,choices=tuple(FACTORS));p.add_argument('height',type=int,nargs='*')
    p.add_argument('--crt',type=int);p.add_argument('--classes',type=int);p.add_argument('--limit',type=int,default=128)
    p.add_argument('--check',action='store_true')
    a=p.parse_args(); expect={(8,4):5_000_000,(6,6):250_000,(4,18):20_000}.get((a.x,a.crt),1)
    classes=expect if a.classes is None else a.classes
    assert 1<=classes<=12_000_000 and 1<=a.limit<=2048
    r=crt(a.x,a.crt,classes,a.limit) if a.crt else run(a.x,a.height)
    if a.check:
        assert not a.height and (classes,a.limit)==(expect,128)
        fn=f'Anchor22X{a.x}SplitReceipt.json' if not a.crt else f'Anchor22X{a.x}CRT{a.crt}Receipt.json'
        assert r==json.loads(Path(__file__).with_name(fn).read_bytes())
    print(json.dumps(r,sort_keys=True))
