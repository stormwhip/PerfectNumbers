"""Replay exact structural low-return exterior linear Euler bounds."""
from math import gcd
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from VerifyMixedReserve import A,B,C,D,P,R,S,X,iroot

Y=P**268*S**101


def verify():
    sys.path.insert(0,str(HERE.parents[2]/'DualKeyBreakthrough2400'/'Theory'))
    from ReserveGrid import improved,getk
    from Summary import banks
    from Priced import pricebank
    raw=banks(39,20); better=improved()
    L0=(getk(raw,268,101)+15)//16
    L1=(getk(better,268,101)+15)//16
    assert (L0,L1)==(297,237)
    rebate_owners=(138902479,104638903,14716545665249,325315045204823183)
    assert gcd(D,X)==1 and R>10**8
    assert all(q>10**8 and gcd(q,D*X)==1 for q in rebate_owners)
    assert all(q%4!=1 or gcd((q+1)//2,7*11*19)>1 for q in rebate_owners)
    # Historical premium sums factors max(1,r^h / m_r^2).
    # The emitter is removed from the entire priced bank. If r<=1e8,
    # drop the premium rather than retain an overlapping lower bound.
    assert all(r%2 and gcd(r,D)==1 for g in pricebank(39,20) for r,i,j in g)
    F=X**40*D**5*Y**78*10**1680
    H0=B**40*2**(2*L0)
    H1=B**40*2**(2*L1)
    old=iroot(H1//F,40)
    assert old==1571667106210709147465544288920934815352
    K=X**280*D**35*Y**546*10**11760
    T=B**280*2**(14*L1)
    fullgood=iroot(T//(K*D**5),280)
    assert fullgood==53705410177480933220956314
    support=[]
    for q,k in ((26,739),(30,515),(35,235),(38,67),(39,11)):
        lower=K*10**(280*q)
        assert lower*10**(5*(k-1))<=T<lower*10**(5*k)
        support.append((q,k))
    def bound(k,mi,ki):
        rhs=(H0 if k in (35,40) else H0*10**1680)*3**(40 if k==0 else k)
        t=k or 40
        return iroot(rhs*mi**78*ki**(78-t)//(F*2**t),40+t)
    assert [bound(k,1,1) for k in (0,35,40)]==[
        137331734404428570042027078755200218537903,2941369250888762793672,137331734404428570042]
    rows=[]
    for i,j in ((0,0),(1,0),(2,0),(0,1),(0,2)):
        M=P**i*S**j
        rows.append(dict(coordinate=[i,j],historical_cap=str(iroot(H1*M**78//F,40)),
            zero_return_emitter_caps=[str(bound(k,M,1)) for k in (0,35,40)],
            low_10E10_return_emitter_caps=[str(bound(k,M,10**10)) for k in (0,35,40)]))
    return dict(old_loss=L0,improved_loss=L1,origin_full_good_q_cap=str(fullgood),
                origin_good_share_thresholds=support,structural_rows=rows)

if __name__=='__main__':
    assert __debug__
    result=verify()
    text=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if len(sys.argv)==3 and sys.argv[1]=='--record':
        with Path(sys.argv[2]).open('x',encoding='utf8') as f:f.write(text)
    else:
        assert len(sys.argv)==1 and json.loads(text)==json.loads((HERE/'Receipt.json').read_bytes())
    print(text,end='')
