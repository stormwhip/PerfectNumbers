"""Late h6 P10 refinements: exact forced owner axes below low J heights."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherLate import OWN,EXTRA,P,Scope,init,scope,sigma,prime,support,exponents,hints_for,T,S,Axis,Multi,price,EV
from H6OtherLinear import scan_tail
from H20Exterior import windows
from H6SquareRoles import interior,exterior
import H18Linear as L

Q=OWN[10];J=max(EXTRA[10][2]);ROOT=[18,6,P,10,Q,2,J]
F={2:(3,30241,73363,4310227,50429437),4:(2092943459751320534549302683152597041245147822701,),
   6:(2633,3254362847,1070764384831,152363709466575923,2165927707046995259650270875377),
   8:(3,3,37,9829,30241,38053,73363,4310227,50429437,72931480416007353747963861090328879727266499313054210476589793)}
A={2:(82,[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34,36,37,38,40]),
   4:(13,[1,2,4,5,6]),6:(19,[1,2,4,5,6,8,9]),8:(9,[1,2,4])}
PART={(2,2):(3,7,151,801995637517),(2,4):(11,71,101,28816057481,2845309525881461),
      (2,6):(13383637,),(2,8):(3,7,19,151,1422523),(2,10):(8009,),
      (2,12):(521,859,911,4733,6709,2891981),(4,1):(2,3,3334939),(4,2):(7,151,640837),
      (4,4):(5,11)}
EV.update({1832930827192347874903237527811:(178144198231171,649401253,),
           25604231286941357185666895933290803781059317:(121524142785255780312016046876469517,),
           121524142785255780312016046876469517:(3375670632923771675333779079901931,),
           3375670632923771675333779079901931:(112522354430792389177792635996731,),
           112522354430792389177792635996731:(94556600362010411073775324367,),
           94556600362010411073775324367:(1187886450262723,)})
ALT={2:(3,19,31,79,8623684549),4:(11,101,191,346721,4570285651,4309650731),6:(7,3613,37632009157,1832930827192347874903237527811),
     8:(3,19,31,79,163,199,56629,19333,13292677,13493899,8623684549,91289217423972133),
     10:(23,67,36653,5696224271,306882042383687,25604231286941357185666895933290803781059317),12:(1249,),14:(3,11,19,31,61,79,101,191,3271,346721,4570285651,8623684549),16:(1327,)}


def run(k,ks,mode,alt=False):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime;Axis.prime=Multi.prime=prime
    r=scope(6)|{P:10,Q:2,J:k};qf=EXTRA[10][2];f=F[k];K=max(f);t,a=A[k];key=ROOT+[k]
    assert sigma(P,10)%Q==0 and sigma(Q,2)==prod(qf) and sigma(J,k)==prod(f)
    if alt:
        assert k==2;K=34695907;t=84;a=list(range(2,41,2));assert any(sigma(a,e)%K==0 for a,e in r.items())
    assert all(prime(p) for p in qf+f+(Q,J,K)) and exponents(r,K,auth=prime)==(1,t,a)
    ks=ks or list(reversed(a));assert len(ks)==len(set(ks)) and set(ks)<=set(a)
    h=tuple(Scope.factors(6))+hints_for(10)+qf+f;out=[];tail=None
    for e in ks:
        ff=(ALT.get(e,()) if alt else PART.get((k,e),()));assert all(prime(p) and sigma(K,e)%p==0 for p in ff)
        x=key+[K,e];rr=r|{K:e};hh=h+ff;s=support(rr,hh,auth=prime)
        z=dict(scope=x,closed=s['closed'],support=s)
        if mode=='price' and not s['closed']:
            if e%2:z=price(rr,hh,x,(T,S,P,Q,J,K))
            else:z=Multi.mixed(6,rr,hh,lim=80,receivers=(T,S,K),banned=s['bans'])
        if mode in ('linear','scan') and not s['closed']:
            assert e%2==0;outer=set(hh)|set(Scope.O.primes(3000));old=L.prime;L.prime=prime
            try:b=L.bank(rr,tuple(outer-set(rr)),(T,S,Q,K),s['bans'])
            finally:L.prime=old
            _,w=windows(*b);i=interior(*b,50000,boxes=True)
            z=dict(scope=x,raw_floor=len(str(int(b[2])))-1,closed_interior=i['closed'],interior_remaining=i['remaining_count'],tested=i['tested'],exterior=[(len(p),sum(map(len,p.values()))) for p in w],closed_exterior=not any(w))
            if mode=='scan' and any(w):
                if tail is None:tail=scan_tail()
                Z=sigma(T,18)//(19*S);assert b[0]>=19**30*T**18*S and b[-1][0][0:2]==(19,Z) and tail==8
                z['scan']=exterior(*b,3000000,details=True,carrier_tail=(Z,tail),split_by_return=True);z['closed_exterior']=z['scan']['closed']
            z['closed']=z['closed_interior'] and z['closed_exterior']
        assert z['scope']==x;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=key,owner=K,strict_naked_tail=t,initial=a,excluded=cut,remaining=sorted(set(a)-set(cut)),closed=set(cut)==set(a),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('j',type=int,choices=F);p.add_argument('e',type=int,nargs='*');p.add_argument('--mode',choices=('support','price','linear','scan'),default='support');p.add_argument('--alt',action='store_true');a=p.parse_args();print(json.dumps(run(a.j,a.e,a.mode,a.alt),sort_keys=True))
