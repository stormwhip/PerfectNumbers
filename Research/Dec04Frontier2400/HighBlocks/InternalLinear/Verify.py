"""Exact linear internal Euler origin cap, disjoint third ordinary input."""
from functools import cache
from math import gcd,isqrt
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from VerifyMixedReserve import A,B,C,D,P,R,S,X,iroot

Y=P**268*S**101
BANS=(7,11,19)
CHAIN13=(13,61,97,3169,3348577,3737657091169,181,79,7)
CHAINS={104:(11,),106:(50077,304081,151,7),108:(1091,1191373,37,7),110:CHAIN13,
        112:(227,709,7),114:(11,),116:CHAIN13,118:(239,19),120:(23,7),122:CHAIN13,
        124:(11,),126:(681229,*CHAIN13),128:CHAIN13,130:(263,7),132:(363889,193,7),
        134:(11,),136:(4933,193,7),138:(1669,929077,7),140:CHAIN13,142:(23,7),
        144:(11,),146:CHAIN13,148:(177941761,7),150:(64745079361,7)}

@cache
def prime(p):
    return p>2 and p%2 and all(p%d for d in range(3,isqrt(p)+1,2))


def chain(h,powers):
    assert (3**(h+1)-1)%(2*powers[0])==0
    assert powers[-1] in BANS
    for r,t in zip(powers,powers[1:]):
        assert prime(r) and r not in (*BANS,3,P,S)
        # For internal Euler, q is >= R; the larger chain node lies outside D.
        assert r<R or r%4!=1 or gcd(r,D)==1
        assert (r*r+r+1)%t==0


def verify():
    sys.path.insert(0,str(HERE.parents[2]/'DualKeyBreakthrough2400'/'Theory'))
    from ReserveGrid import improved,getk
    bank=improved()
    loss=(getk(bank,268,101)+15)//16
    assert loss==237
    rebate_owners=(138902479,104638903,14716545665249,325315045204823183)
    assert gcd(D,X*3)==1 and all(gcd(q,D*X*3)==1 for q in rebate_owners)
    assert pow(3,15,P)==P-1
    assert next(d for d in range(1,S) if pow(3,d,S)==1)==807
    assert (3**807-1)%(S*S)!=0
    assert X*D*3**1861<=B<X*D*3**1862 and 1862<S
    # Exponent h is even; 807 * 2 is even and 3*807 > 1862.
    assert 1614%2==0 and 2421>1862
    F=X**40*D**5*Y**78
    G=B**40*2**(2*loss)
    assert F*3**(40*806)*R**35>G*S**78
    assert F*3**(40*150)*R**35<=G<F*3**(40*152)*R**35
    cutoff=iroot(G//(F*10**1680),35)
    assert cutoff==624943340284124559938914566348211180326363120
    width={l:max(0,(cutoff-(R+(1-R)%(4*l)))//(4*l)+1) for l in (269,103)}
    for h,paths in CHAINS.items():
        chain(h,paths)
    cap=min(h for h in CHAINS if all(k in CHAINS for k in range(h,151,2)))-2
    # Raise the mixed reserve to scale 280; the internal Euler power is
    # handled by the old 1/8 refund, independently of every good ordinary owner.
    # If all ordinary rows are good then their full support is D/q,
    # giving power 245-5=240 after substituting G_good=D/q.
    total=B**280*2**(loss*14)
    const=X**280*D**35*Y**546*10**11760
    all_good_cap=iroot(total//(const*D**5),240)
    share=[]
    for k in (30,35,40,41,42,43,44):
        needed=total//(const*10**(245*k))
        l,r=-1,756
        assert 10**(5*r)>needed
        while r-l>1:
            m=(l+r)//2
            if 10**(5*m)>needed:r=m
            else:l=m
        share.append((k,r))
    caps=[(ij,iroot(G*(P**ij[0]*S**ij[1])**78//(F*10**1680),35))
          for ij in ((0,0),(10,0),(0,4),(0,15),(0,29))]
    all_good_width={l:max(0,(all_good_cap-(R+(1-R)%(4*l)))//(4*l)+1) for l in (269,103)}
    assert all_good_cap==1043168291252727478201022429332
    assert share==[(30,725),(35,480),(40,235),(41,186),(42,137),(43,88),(44,39)]
    assert cap==102
    return dict(high_third_origin_cap=cap, priced_third_origin_cap_before_chains=150,
                all_good_origin_q_cap=str(all_good_cap), mixed_good_share_at_decade_cutoff=share,
                high_chain_exponents=sorted(CHAINS), all_internal_origin_q_cap=str(cutoff),
                origin_raw_progression_widths={str(k):str(v) for k,v in width.items()},
                all_good_origin_raw_widths={str(k):str(v) for k,v in all_good_width.items()},
                illustrative_refunded_q_caps=[(ij,len(str(q))-1) for ij,q in caps])

if __name__=='__main__':
    assert __debug__
    print(json.dumps(verify(),sort_keys=True),flush=True)
