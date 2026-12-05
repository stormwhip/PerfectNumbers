"""Exact x8 only-sextic advance by paid placement geometry and optional CRT."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X8SexticPaid as P
from X8SexticPaid import branches,cert,small_rows,sigma,T,Q
from X4Parity import blocks
from X24Deep import discount_gate
from Carrier import scan
from BigPrime import PrimeRegistry
import D2


def run(e,carrier=False):
    # Later authenticated factors change only their keyed owner height.
    f,pc=P.F,P.cert;check=cert
    if e==30:P.F=f|{31:f[31]+(15022631993,2271165214807)}
    if e in (18,22):
        fname,them,index=(('X8Sextic18Chains.jsonl',(1507735385238195018469,65575515064382458691783015911),19) if e==18 else ('X8MediumChainsDraft.jsonl',(1761704046212434183439988097993491513384011631369185019258152416904779,),23))
        bnk={str(z[0][0]):z for l in Path(__file__).with_name(fname).read_bytes().splitlines() if isinstance((z:=json.loads(l)),list) and z[0][0] in them}
        R=PrimeRegistry(bnk);assert set(bnk)==set(map(str,them)) and all(R(q) for q in them)
        def check(q):return R(q) if q in them else cert(q)
        P.F=f|{index:f[index]+them};P.cert=check
    try:(k,sc,B,s,c,b,ban),=branches((e,))
    finally:P.F,P.cert=f,pc
    p=json.loads(Path(__file__).with_name('OnlySexticRefinementReceipt.json').read_bytes())['x8']
    assert sc==p['scope']+[Q,k] and e in p['sextic_remaining'] and Q==p['sextic_owner'] and ban=={5,7,11}
    if e in (2,4,8):
        q=153531434758538028604889;rr=PrimeRegistry({str(q):json.loads(Path(__file__).with_name('X8GlobalSexticChain.json').read_bytes())})
        assert rr(q) and c.d%q==0 and sigma(sc[5],6)%q==0
        oldcheck=check
        def check(p):return rr(p) if p==q else oldcheck(p)
        b=b|{q}
    n={q:T.R.C.valuation(c.d,q) for q in b if c.d%q==0};assert all(check(q) for q in n)
    t=blocks(s,c,n);assert t is not None
    rows=dict(s.exact);ts=tuple(q for q,h in s.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**h);g=discount_gate(B,rows,c,n)
    old=D2.small_rows,D2.registry;D2.small_rows,D2.registry=small_rows,lambda:check
    try:z,U=D2.geometry(B,rows,c,ts,n,t,lambda q,h:g(q,h) and q not in ban and all(sigma(q,h)%r for r in ban))
    finally:D2.small_rows,D2.registry=old
    h=z['counts'];base=[len(z['interior']),h['named_placement'],h['ordinary_placement'][0]];cs=[]
    fresh=0;fresh_cut=not base[2]
    if e==12 and carrier:
        candidates=set();primes=T.O.primes(50000)
        for items in z['fresh_order_pairs'].values():
            for M,a,b in items:
                lo=(a+2*M)//(2*M);hi=(b+1)//(2*M);lo+=lo%2==0
                assert hi-lo<=1024
                candidates.update(2*M*j-1 for j in range(lo,hi+1,2))
        fresh=len(candidates);assert fresh==19
        fresh_cut=all(q in ban or any((q+1)%p==0 for p in ban) or pow(2,q-1,q)!=1 or any(q>p and q%p==0 for p in primes) for q in candidates)
    if carrier and not any(base[:2]) and fresh_cut:
        for i,(k,Z) in enumerate(t):
            if z['merged'][i]:cs.append(scan(ts,k,Z,U[i+1],z['merged'][i],1000001,128,36000000,z['geometry_order_pairs'][i],False,True,True))
        assert bool(cs)==bool(any(h['ordinary_placement'][1:]))
        closed=all(not(c['divisors'] or c['guarded'] or c['oversize']) for c in cs)
    else:closed=not any(base) and not z['exterior'] and not any(h['ordinary_placement'])
    out=dict(scope=sc,closed=closed,geometry_counts=h,roles=[*base,len(z['exterior'])],blocks=[k for k,_ in t],carrier=cs,new_original_exclusions=[])
    if e==12:out['fresh_linear']=dict(candidates=fresh,excluded=fresh_cut)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int);p.add_argument('--carrier',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height,a.carrier)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X8SexticGeometry{a.height}'+('Carrier' if a.carrier else '')+'Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
