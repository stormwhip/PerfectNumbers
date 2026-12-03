"""Exact high-length elimination for the small, zero-return, linear emitter."""
from collections import Counter
from functools import cache
from math import gcd, prod
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent),str(HERE.parents[2]/'Dec02Frontier2400')]
from VerifyMixedReserve import A,B,C,D,P,R,S,X,iroot
from VerifyOrigin85 import prime as prime64
from FastOriginNet import net

SPLIT={
(3,40):(83,2526913,86950696619),(5,40):(2238236249,5079304643216687969),
(3,42):(431,380808546861411923),(5,42):(1644512641,172827552198815888791),
(3,46):(1223,21997,5112661,96656723),(5,46):(177635683940025046467781066894531,),
(3,48):(491,1093,4019,8233,131713,51157),(5,48):(19531,227376585863531112677002031251),
(3,50):(13,1871,34511,12853,99810171997),(3,52):(107,24169,3747607031112307667),
(5,52):(5960555749,17154094481,27145365052629449),
(3,56):(13,229,1597,248749,363889,1824179209),
(3,58):(14425532687,489769993189671059),(5,58):(21180247636732981,2047572230657338751575051),
(3,60):(603901,105293313660391861035901),(5,60):(8419,918585913061,140194179307171898833699259),
(3,62):(13,757,1093,368089,144542918285300809),
(3,66):(221101,441019876741,475384700124973),
(3,68):(13,47,277,1001523179,2461243576713869557),
(3,70):(3754733257489862401973357979128773,),
(3,72):(11243,20149,15768033143,9460375336977361),
(3,76):(23,1093,3851,51457561,7151459701,76831835389),
(3,78):(432853009,392038110671,145171177264407947),
(3,80):(13,109,433,757,3889,8209,1190701,12557612956332313),
(3,82):(167,12119,1036745531,950996059627210897943351),
(3,86):(13,59,28537,74821,32234893,20381027,150224123975857),
(3,88):(179,1611479891519807,5042939439565996049162197),
(3,90):(1093,797161,4011586307,3745603812007166116831643),
(3,92):(13,683,1117,102673,4404047,26273701844015319144827917),
}
POCK={
172827552198815888791:(978594469,810091),
177635683940025046467781066894531:(42272797713043,332207361361),
227376585863531112677002031251:(519499,7603,449,379),
2047572230657338751575051:(345835715784134977,),
140194179307171898833699259:(13568242433,22223351),
105293313660391861035901:(419460012167869,),
3754733257489862401973357979128773:(374857981681,2664097031),
950996059627210897943351:(6193396676178514477,),
5042939439565996049162197:(1269699947531,72919087),
3745603812007166116831643:(3996503920492271,),
26273701844015319144827917:(4981237066807,207169),
}
CHILD={
(3,66,441019876741):475384700124973,(3,66,475384700124973):441019876741,
(3,68,2461243576713869557):1001523179,(3,76,7151459701):76831835389,
(3,78,432853009):145171177264407947,(5,40,2238236249):5079304643216687969,
(5,40,5079304643216687969):2238236249,(5,42,1644512641):172827552198815888791,
(3,50,99810171997):49905085999,(5,52,5960555749):17154094481,
(3,60,105293313660391861035901):2154779629,
}

@cache
def prime(n):
    if n < 2**64:
        return prime64(n)
    f=POCK[n]; fac=prod(f)
    assert len(set(f))==len(f) and all(prime64(p) for p in f)
    assert (n-1)%fac==0 and fac**2>n and pow(2,n-1,n)==1
    assert all(gcd(pow(2,(n-1)//p,n)-1,n)==1 for p in f)
    return True


def sigma(r,h):
    return (r**(h+1)-1)//(r-1)


def verify():
    sys.path.insert(0,str(HERE.parents[2]/'Conserved2400'/'D'))
    from Summary import getk,banks
    loss=(getk(banks(39,20),268,101)+15)//16
    assert loss==297
    q0=10**8+1; Y=P**268*S**101
    F=X**40*D**5*Y**78*10**1200; H=B**40*2**594
    W=iroot(H//F,40)
    assert W==12573336849685673179724354311367478522820441284883378
    assert q0*13**40>W and q0*3**94>W
    banned=7*11*19; targets=P*S
    ct=Counter(); used=set(); survivors={}
    for r in (3,5):
        for h in range(40,94,2):
            if r**h*q0>W:
                break
            ct['affordable_r_h']+=1
            val=sigma(r,h)
            if gcd(val,banned*targets)>1:
                ct['ban_or_nonzero_flow']+=1
                continue
            ff=SPLIT[r,h]; used.add((r,h))
            assert prod(ff)==val and all(prime(t) for t in ff)
            for q,e in Counter(ff).items():
                if e!=1 or q<q0 or q%4!=1 or gcd(q+1,banned*targets)>1 or gcd(q,D*X)>1 or q*r**h>W:
                    continue
                t=CHILD[r,h,q]; survivors[r,h,q]=t
                assert t>10**8 and t not in (q,r) and gcd(t,D*X*banned)==1 and prime(t)
                assert (val%t==0 or (q+1)//2%t==0)
                cost,minimum=net(t)
                assert F*(q*r**h)**40*cost.numerator**2>H*cost.denominator**2
    assert used==set(SPLIT) and survivors==CHILD
    assert ct==dict(affordable_r_h=39,ban_or_nonzero_flow=10),(ct,len(used))
    return dict(joint_budget=str(W),affordable_r_h=ct['affordable_r_h'],
        initial_ban_or_nonzero_flow=ct['ban_or_nonzero_flow'],certified_factorizations=len(used),
        charged_satellites=[[*pair,t] for pair,t in sorted(survivors.items())],max_emitter_h=38,max_order=39)

if __name__=='__main__':
    assert __debug__
    print(json.dumps(verify(),sort_keys=True),flush=True)
