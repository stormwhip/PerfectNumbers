"""Portable audit of the *scope* of a fully replayed K148 delta, not a replacement for pricing."""
import argparse,json
from pathlib import Path
from math import prod,isqrt,gcd
H=Path(__file__).resolve().parent; L=H.parents[1]/'ExactPricing2400/LinearPilot';R=7900000000000
PRIOR=('Budget145Q539Delta','Budget146Q538Delta','Budget147Q12e536Delta','Budget147Q537Delta')
read=lambda f:json.loads(f.read_bytes())

def audit(d):
    old={tuple(t['key']):t['upper'] for t in read(L/'Budget144Q540Power.json')['tests'] if t['lower']==R and t['result']['excluded']}
    for z in [*(read(L/(n+'.json')) for n in PRIOR),d]:
        tested={};prefix=dict(old);parts=set();money=0
        for t in z['tests']:
            key=tuple(t['key']);lo,hi=t['interval'];k=key,lo,hi;assert k not in tested and key[2]==t['power'] and t['result']['excluded'] is True
            assert 0<=t['result']['tested']<=t['result']['candidates']<=10**8;tested[k]=t['result'];money+=t['result']['candidates']
        for p in z['partition']:
            key=tuple(p['key']);lo,hi=p['interval'];assert key not in parts and key[0]==269 and key[2]==p['power'] and lo==R<=hi;parts.add(key)
            prev=min(hi,prefix.get(key,R-1));assert p['inherited']==([R,prev] if prev>=R else None)
            expected=[[prev+1,hi]] if prev<hi else [];assert p['gaps']==expected
            for a,b in expected:del tested[key,a,b]
            old[key]=max(hi,prefix.get(key,0))
        assert not tested and money<=10**8
    K=10**148;assert len(d['partition'])==17 and len(d['tests'])==15 and int(d['Q'])==10**536 and int(d['K'])==K
    assert int(d['K_A'])==K*5000000000000//R and d['total_candidates']==money
    # A fixed owner costs its ordinary even valuation once, not once per occurrence of an emitted prime.
    r,a,t=d['mass']['frontier_hint'];assert (r,a,t)==(3500201,4,689261) and all(t%x for x in range(2,isqrt(t)+1)) and (r**5-1)//(r-1)==5*t*43553027765095258741
    D=(31**269-1)//(30*3229)*((3229**103-1)//3228);assert gcd(t,D)==1 and t<10**536
    paid=3**102*5**2*43**4*r**a*109**12*271**6*331**6;assert K//paid==114695021259<t*t and all(t!=x for x in (3,5,43,r,109,271,331,31,3229))
    c7=[t for t in d['tests'] if t['key']==[269,7,1]];assert len(c7)==1
    from C7 import LO,HI
    assert c7[0]['interval']==[LO,HI] and c7[0]['result']['candidates']==80437996 and c7[0]['result']['tested']==0
    return money
if __name__=='__main__':
    import sys;sys.path.insert(0,str(H));p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);a=p.parse_args();print('PASS scoped partition, ownership and c7: ',audit(read(a.receipt)))
