"""Fourth alternate axes for low P10/Q²/J²/K heights under exact inherited bans."""
import argparse,json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P10Daughter import OWN,EXTRA,P,Q,J,ROOT,F,ALT,EV,Scope,init,scope,sigma,prime,support,exponents,hints_for,T,S,Axis,Multi,price,windows,interior,exterior,scan_tail,L

K=34695907
AX={2:(8623684549,62,[4,6,10,12,16,18,22,24,28,30]),4:(4570285651,60,[2,8,10,12,16,18,22,26,28]),
    6:(1832930827192347874903237527811,19,[2,6,8]),8:(91289217423972133,31,[2,4,6,8,10,12,14]),
    10:(25604231286941357185666895933290803781059317,12,[1,2,4,5])}
from H6P1Last import EV as _P1_PROVED_EV  # Shared exact p-1 witness registry.
EV.update({6289928067330635361041:(253003,10632754373,),
           258193722597758463285239897228722223984927:(2483157231315840497848005320632462867,),
           2483157231315840497848005320632462867:(14237087,27739379,3547907202199,),
           258864789566687370524499374969329:(4339047707,341252838349999,),
           4094365148871946567456703018627395376301965176020783883:(1758920246702931932057147,2808003059,),
           1758920246702931932057147:(648610003,445584995237,)})
PART={(2,4):(71,77895630797902657082086040604345134731),
      (2,6):(1592984286127947413,258193722597758463285239897228722223984927),
      (4,2):(3,13,1815337,271231,1087741),
      (4,4):(5,151,91871487904211,6289928067330635361041),
      (4,6):(7,43,673,879790759,197526847519,258864789566687370524499374969329),
      (4,8):(3,13,271231,1087741,1815337),
      (6,2):(3,273517,4094365148871946567456703018627395376301965176020783883)}


def run(k,vs,mode):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime;Axis.prime=Multi.prime=prime
    base=scope(6)|{P:10,Q:2,J:2};r=base|{K:k};qf=EXTRA[10][2];jf=F[2];kf=ALT[k];R,t,a=AX[k]
    assert sigma(P,10)%Q==0 and sigma(Q,2)==prod(qf) and sigma(J,2)==prod(jf)
    assert any(sigma(p,e)%K==0 for p,e in base.items()) and sigma(K,k)%R==0
    assert all(prime(v) and sigma(K,k)%v==0 for v in kf) and all(prime(v) for v in qf+jf+(Q,J,R,K))
    h=tuple(Scope.factors(6))+hints_for(10)+qf+jf+kf;s0=support(r,h,auth=prime);assert not s0['closed'];bans=s0['bans']
    c,tail,axis=exponents(r,R,bans,auth=prime);assert c==1 and tail==t and set(axis)<=set(a)
    if k in (2,4,8):assert bans==[5,7] and axis==a
    if k==6:assert {5,11}<=set(bans)
    key=ROOT+[2,K,k];vs=vs or list(reversed(axis));assert len(vs)==len(set(vs)) and set(vs)<=set(axis);out=[];tt=None
    for u in vs:
        if mode=='price':
            # Replay the original mixed/support cover; later complete output
            # hints belong to the independent prepaid anonymous cover.
            f={(2,4):(71,), (4,2):(3,13,1815337,271231,1087741),
               (4,8):(3,13,271231,1087741,1815337)}.get((k,u),())
        else:f=PART.get((k,u),())
        assert all(prime(v) and sigma(R,u)%v==0 for v in f)
        rr=r|{R:u};hh=h+f;x=key+[R,u];s=support(rr,hh,auth=prime);z=dict(scope=x,closed=s['closed'],support=s)
        if mode=='price' and not s['closed']:
            if u%2:z=price(rr,hh,x,(T,S,P,Q,J,R))
            else:z=Multi.mixed(6,rr,hh,lim=80,receivers=(T,S,R),banned=sorted(set(bans+s['bans'])))
        if mode in ('linear','scan') and not s['closed']:
            assert u%2==0;outer=set(hh)|set(Scope.O.primes(3000));old=L.prime;L.prime=prime
            try:b=L.bank(rr,tuple(outer-set(rr)),(T,S,Q,R),sorted(set(bans+s['bans'])))
            finally:L.prime=old
            _,w=windows(*b);i=interior(*b,50000,boxes=True);z=dict(scope=x,raw_floor=len(str(int(b[2])))-1,closed_interior=i['closed'],interior_remaining=i['remaining_count'],tested=i['tested'],exterior=[(len(p),sum(map(len,p.values()))) for p in w],closed_exterior=not any(w))
            if mode=='scan' and any(w):
                if tt is None:tt=scan_tail()
                Z=sigma(T,18)//(19*S);assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z) and tt==8
                z['scan']=exterior(*b,3000000,details=True,carrier_tail=(Z,tt),split_by_return=True);z['closed_exterior']=z['scan']['closed']
            z['closed']=z['closed_interior'] and z['closed_exterior']
        assert z['scope']==x;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=key,owner=R,strict_naked_tail=t,initial=axis,excluded=cut,remaining=sorted(set(axis)-set(cut)),closed=set(cut)==set(axis),bans=bans,results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('k',type=int,choices=AX);p.add_argument('e',type=int,nargs='*');p.add_argument('--mode',choices=('support','price','linear','scan'),default='support');a=p.parse_args();print(json.dumps(run(a.k,a.e,a.mode),sort_keys=True))
