"""Replay the independent exact q457 splitter; --diagnostic tests relaxed CRT profiles."""
import json
from math import gcd,lcm,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import seed
from BigPrime import prime64
from Verify import _seed,_arithmetic,_split,_vp
from CycloSupply import _orders


def first_odd(residue,modulus,minimum):
    x=residue+modulus*((minimum-residue+modulus-1)//modulus)
    return x if x%2 else x+modulus


def check(state,bound,num,den):
    p,t=457,398581
    x=_arithmetic(state); exact=dict(state.exact)
    excluded=state.ban|exact.keys(); cap=bound//x.x
    g,h=(exact[z]-_vp(x.sigma,z)[0] for z in (p,t))
    assert state.euler and (g,h)==(201,101)
    assert p-1==prod((2,2,2,3,19)) and all(prime64(z) for z in (2,3,19,p,t))
    assert [d for d in range(1,p) if d%2 and (p-1)%d==0]==[1,3,19,57]
    # Exclude LTE length shifts: order one, order three at 5 or >=17,
    # and all higher orders. For t, even the usual stock relaxation fails.
    assert {3,7,11,13}<=excluded and pow(5,3,p)!=1
    assert cap<min(915**456,17**1370,5**(19*p-1), (2*t+1)**(t-1),5**(3*t-1))
    if (p**g*t**h)**num<=cap**den:
        return {'result':'OPEN_WEIGHT','crt_pairs':0}
    A=_orders(p,g,cap,5,2,excluded)
    C=_orders(t,h,cap,5,2,excluded)
    count=0
    # Skip only proved impossible bases. A remaining violating affordable
    # representative can still be a pseudoprime above the 64-bit boundary.
    for o,left in A.items():
        for d,right in C.items():
            if o==d==1: continue
            e=lcm(o,d)-1
            assert e>0 and e%2==0
            if 5**e>cap:continue
            for m,rs,lo in left:
                for n,ss,hi in right:
                    if max(lo,hi)**e>cap:continue
                    assert gcd(m,n)==1
                    inv=pow(m,-1,n)
                    w=m*n
                    for r in rs:
                        for s in ss:
                            count+=1
                            if count>2_000_000:return {'result':'OPEN_ENUMERATION_LIMIT','crt_pairs':count}
                            z=first_odd(r+m*((s-r)*inv % n),w,5)
                            assert z%m==r%m and z%n==s%n
                            while z in excluded or (z<2**64 and not prime64(z)):
                                z+=2*w
                            if z**e<=cap and z**(e*den)<w**num:
                                return {'result':'OPEN_RELAXED_CRT_WITNESS','crt_pairs':count,'orders':[o,d],
                                        'moduli':[m,n],'base':z,'exponent':e}
    return {'result':'PRICE_EXCEEDS_BUDGET','crt_pairs':count}


def split_report():
    B,s=_seed(seed(102,201,457)); a=_arithmetic(s); q=46663
    assert prime64(q) and _vp(a.d,q)[0]==1
    direct=a.x*a.d
    assert direct*q**38<=B<direct*q**39
    exps=list(range(2,39,2))
    rows=list(_split(s,a,q,B))
    assert [dict(row.exact)[q] for row in rows]==exps
    result=[]
    anchor=_arithmetic(rows[0]); anchor_cap=B//anchor.x
    for e,row in zip(exps,rows,strict=True):
        r=_arithmetic(row)
        if r.conflict: status='conflict'
        elif r.x*r.d>B: status='size'
        elif r.sigma>2*r.x: status='abundancy'
        elif e==2:
            ans=check(row,B,7,6)
            assert ans=={'result':'PRICE_EXCEEDS_BUDGET','crt_pairs':119456}
            status='independent-guarded-joint'
        else:
            assert e in (8,12,16,18) and result[0]['status']=='independent-guarded-joint'
            assert set(dict(row.exact))==set(dict(rows[0].exact)) and row.ban==rows[0].ban
            cap=B//r.x
            assert cap<anchor_cap
            g,h=[dict(row.exact)[p]-_vp(r.sigma,p)[0] for p in (457,398581)]
            assert (g,h)==(201,101) and (457**g*398581**h)**7>cap**6
            # The already-proven per-row inequality is uniform for any ordinary
            # row with the same exclusions and affordable under anchor_cap.
            status='inherited-row-inequality-smaller-budget'
        result.append({'exponent':e,'status':status,'direct_floor10':len(str(r.x*r.d))-1})
    remaining=[r['exponent'] for r in result if r['status']=='open']
    assert not remaining and [r['exponent'] for r in result if r['status']=='inherited-row-inequality-smaller-budget']==[8,12,16,18]
    return {'scope':[102,201,457],'pivot':q,'forced_valuation':1,'raw_tail':40,
            'conditional_even_tail':40,'cases':result,'open_after_independent_child_check':remaining}


def main():
    assert __debug__
    if not sys.argv[1:] or sys.argv[1:]==['--split']:
        report=split_report()
        pin=Path(__file__).resolve().with_name('Split457Complete.json')
        assert report==json.loads(pin.read_bytes())
        print(json.dumps(report,indent=2)); return
    assert sys.argv[1:]==['--diagnostic']
    b,s=_seed(seed(102,201,457))
    u=next(z for z in _split(s,_arithmetic(s),46663,b) if dict(z.exact)[46663]==2)
    v=next(z for z in _split(u,_arithmetic(u),34297,b) if dict(z.exact)[34297]==4)
    for name,row in [('root',s),('46663^2',u),('34297^4',v)]:
        for n,d in [(15,14),(7,6),(2,1)]:
            print(json.dumps({'node':name,'weight':[n,d],**check(row,b,n,d)}),flush=True)


if __name__=='__main__':main()
