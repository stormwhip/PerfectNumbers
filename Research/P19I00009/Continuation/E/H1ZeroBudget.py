"""Single-process optional-source T budget on scoped h1/v3=0 five-height batches.

The only absent prime used here is 3; the positive-three conditional bans
are inapplicable. For the replay of the first 25 strict exclusions use
--frozen, optionally --cold to recheck the two local predecessor receipts.
--mid additionally replays the disjoint medium-high exploratory batch.
The historical least-extra-prime partition is a different axis.
"""
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Lead')]
from H1Five import run as five
from H1FiveNear import run as five_near
from H1Budget48 import jointly, abundance_joint
import H1JointPrice as P
from H1Positive66 import small_data

SELECTION=(644,658,660,672,676)
EXPECTED=((644,2375,2547,8,27),(658,2367,2533,3,3),(660,2362,2507,1,3),
          (672,2378,2516,1,2),(676,2384,2518,1,2))
EXPECTED_BOTH=((2,2053,False),(648,2525,True),(4,2054,False),(638,2544,True),(6,2067,False),
               (652,2513,True),(10,2053,False),(620,2609,True),(12,2054,False),(626,2556,True))
EXPECTED_HIGH=((646,2519),(636,2514),(642,2495),(640,2512),(628,2526),(614,2639),(634,2504),(632,2494),
               (624,2528),(630,2495),(608,2602),(622,2513),(594,2583),(584,2561),(618,2478))
EXPECTED_MID=((500,2436,True),(492,2422,True),(502,2415,True),(496,2415,True),(498,2424,True),
              (458,2513,True),(488,2393,False),(484,2451,True),(490,2420,True),(474,2456,True),
              (476,2396,False),(486,2416,True),(480,2386,False),(464,2518,True),(454,2431,True))
EXPECTED_NEXT=((602,2529),(616,2476),(610,2472),(604,2528),(612,2474),(606,2478),(566,2658),
               (596,2487),(600,2465),(598,2491),(590,2464),(574,2578),(588,2503),(592,2460),
               (586,2492),(582,2476),(580,2493),(560,2505),(578,2456),(572,2462))


def live_scope(cold=False):
    old=json.loads((HERE/'H1FiveReceipt.json').read_bytes())
    near=json.loads((HERE/'H1FiveNearReceipt.json').read_bytes())
    assert old['scope']==near['scope']==[18,1,0] and old['target']==near['target']==5
    assert near['prior']==len(old['open'])==342
    top={e for e,f in old['open'] if f>=near['selected_floor']}
    assert set(map(int,near['results']))==top
    mid={int(e) for e,r in near['results'].items() if r[0]=='open'}
    left=({e for e,_ in old['open']}-top)|mid
    assert len(left)==near['remaining']==329 and mid==set(SELECTION)
    if cold:
        assert five()==old and five_near()==near
    floors={e:f for e,f in old['open'] if e in left}
    floors.update((int(e),r[1]) for e,r in near['results'].items() if r[0]=='open')
    return floors


def choose(floors, mode, offset, count):
    assert 0<=offset and 1<=count<=20
    if mode=='pilot':return SELECTION
    ordered=sorted((e for e in floors if e not in SELECTION),key=lambda e:(floors[e],e))
    if mode=='high':ordered.reverse()
    if mode=='both':
        ordered=[ordered[j//2] if j%2==0 else ordered[-1-j//2] for j in range(len(ordered))]
    return tuple(ordered[offset:offset+count])


def next_high(floors):
    old=set(SELECTION)|set(choose(floors,'both',0,10))|set(choose(floors,'high',5,15))|set(choose(floors,'high',75,15))
    order=sorted((e for e in floors if e not in old),key=lambda e:(floors[e],e),reverse=True)
    return tuple(order[:20])


def run(es=SELECTION, *, cold=False):
    assert __debug__
    floors=live_scope(cold)
    prior=len(floors)
    assert set(es)<=floors.keys() and es and len(es)==len(set(es))
    B,T=P.B,P.T
    # The 3-axis is absent, so L is only a formal scale with exponent 0.
    L=2; A=0; bans=(3,)
    ps,root=small_data()
    results=[]
    for e in es:
        fixed={**P.F,5:e}
        P._proof_inputs(fixed,bans,L,4)
        X,Y,D=P.state(fixed)
        assert D%3!=0 and P.val(Y,3)==0
        gaps={q:u-P.val(Y,q) for q,u in fixed.items()}
        J=gaps.pop(T)
        assert 0<=J<=P.D0 and min(gaps.values())>=0
        assert ps[-1]<=P.CAP and ps[0]==2
        known=tuple(P.divisors(D,root))
        reg=P.O.owner_registry()
        assert len(known)==len(set(known)) and all(reg(p) and D%p==0 and p not in fixed and p not in bans for p in known)
        parity={p:(lambda v:v+v%2)(P.val(D,p)) for p in known}
        rough=P.strip(D,known)
        blocks=P.components([P.strip(b,(2,*fixed,*known)) for p,u in fixed.items() for b in P.cyclo(p,u+1)])
        assert gcd(rough,root[0])==1 and prod(blocks)==rough
        debt=sum(isqrt(b)**2!=b for b in blocks)
        raw=X*rough*(P.CAP+1)**debt*prod(p**u for p,u in parity.items())
        U=B//raw
        ar={**fixed,**parity}
        nx=prod(q**u for q,u in ar.items())
        ny=prod(P.R.C.sigma(q,u) for q,u in ar.items())
        if ny>2*nx:
            results.append(dict(v5=e,closed=True,reason='mandatory_abundance',raw_floor=len(str(raw))-1))
            continue
        if not U:
            results.append(dict(v5=e,closed=True,reason='mandatory_mass',raw_floor=len(str(raw))-1))
            continue
        caps=(J,A,*gaps.values())
        dp={(0,)*len(caps):1}
        for p,u in parity.items():
            w=p**u
            col={}
            for c,j,a in P.columns(p,u,U*w,gaps,(J,A),bans):
                # Recover the exact even height from a prime power column.
                h=P.val(c,p)
                d=p-1
                moduli=(d*q**(g+1) for q,g in gaps.items())
                sigmod=lambda m: ((pow(p,h+1,m)-1)%m)//d
                v=(j,a,*(P.val(sigmod(m),q) for m,q in zip(moduli,gaps)))
                col.setdefault(v,c)
            nxt={}
            for v,x in dp.items():
                for w,c in col.items():
                    s=tuple(a+b for a,b in zip(v,w))
                    if all(a<=b for a,b in zip(s,caps)):
                        y=x*c
                        if s not in nxt or y<nxt[s]:nxt[s]=y
            dp=nxt
        if not dp:
            results.append(dict(v5=e,closed=True,reason='empty_named',raw_floor=len(str(raw))-1))
            continue
        named={v:Fraction(w*w,T**(4*v[0])) for v,w in dp.items()}
        inputs=(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named)
        floor0=X*X*T**(4*J)
        pure=floor0*jointly(*inputs)
        plus=floor0*abundance_joint(*inputs)
        assert plus>=pure
        fmt=lambda x:(len(str(x.numerator//x.denominator))-1)//2
        results.append(dict(v5=e,closed=plus>B*B,raw_floor=len(str(raw))-1,return_floor=fmt(pure),
                            abundance_return_floor=fmt(plus),T_deficit=J,named=len(known),dp=len(dp)))
    return dict(scope=[18,1,0],prior=prior,selected=list(es),results=results,
                remaining=prior-sum(r['closed'] for r in results))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('e',type=int,nargs='*')
    cli.add_argument('--cold',action='store_true',help='also replay the two local five-height parent receipts')
    cli.add_argument('--check',action='store_true',help='compare one published exact batch')
    cli.add_argument('--frozen',action='store_true',help='replay the disjoint 30-coordinate, 25-exclusion initial union')
    cli.add_argument('--mid',action='store_true',help='add 15 disjoint medium-high coordinates to the frozen union')
    cli.add_argument('--all-frozen',action='store_true',help='also replay the last disjoint 20-leaf batch')
    cli.add_argument('--mode',choices=('pilot','low','high','both','next-high'),default='pilot')
    cli.add_argument('--offset',type=int,default=0)
    cli.add_argument('--count',type=int,default=10)
    args=cli.parse_args()
    if args.all_frozen:
        args.frozen=args.mid=True
    assert not args.mid or args.frozen
    if args.frozen:
        fs=live_scope(args.cold)
        parts=(SELECTION,choose(fs,'both',0,10),choose(fs,'high',5,15))
        if args.mid:
            parts += (choose(fs,'high',75,15),)
        if args.all_frozen:
            parts += (next_high(fs),)
        assert len(set().union(*parts))==sum(map(len,parts))==(65 if args.all_frozen else 45 if args.mid else 30)
        rows=[run(es) for es in parts]
        assert tuple(tuple(r[k] for k in ('v5','raw_floor','return_floor','named','dp')) for r in rows[0]['results'])==EXPECTED
        assert tuple(tuple(r[k] for k in ('v5','return_floor','closed')) for r in rows[1]['results'])==EXPECTED_BOTH
        assert tuple(tuple(r[k] for k in ('v5','return_floor')) for r in rows[2]['results'])==EXPECTED_HIGH
        assert all(r['closed'] for i in (0,2) for r in rows[i]['results'])
        if args.mid:
            assert tuple(tuple(r[k] for k in ('v5','return_floor','closed')) for r in rows[3]['results'])==EXPECTED_MID
        if args.all_frozen:
            assert tuple(tuple(r[k] for k in ('v5','return_floor')) for r in rows[4]['results'])==EXPECTED_NEXT
            assert all(r['closed'] for r in rows[4]['results'])
        closed=sorted(r['v5'] for row in rows for r in row['results'] if r['closed'])
        assert len(closed)==(57 if args.all_frozen else 37 if args.mid else 25)
        print(json.dumps(dict(scope=[18,1,0],prior=len(fs),closed=closed,remaining=len(fs)-len(closed)),sort_keys=True))
        sys.exit(0)
    if args.e:
        assert len(args.e)<=20
    fs=live_scope()
    es=tuple(args.e) or (next_high(fs) if args.mode=='next-high' else choose(fs,args.mode,args.offset,args.count))
    z=run(es,cold=args.cold)
    if args.check:
        assert not args.e and z['scope']==[18,1,0] and z['prior']==329 and z['remaining']==324
        assert all(r['T_deficit']==17 and r['return_floor']==r['abundance_return_floor'] for r in z['results'])
        if args.mode=='pilot':
            assert all(r['closed'] for r in z['results'])
            assert tuple(tuple(r[k] for k in ('v5','raw_floor','return_floor','named','dp')) for r in z['results'])==EXPECTED
        else:
            assert (args.mode,args.offset,args.count)==('both',0,10)
            assert tuple(tuple(r[k] for k in ('v5','return_floor','closed')) for r in z['results'])==EXPECTED_BOTH
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
