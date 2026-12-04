"""Fixed Euler P¹, exact small q rows, and one additional forced owner."""
import argparse,json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNested import P,P1PART,Scope,init,scope,sigma,prime,support,exponents,hints_for,OWN,AX,price,T,S,EV
EV.update({712915869767830510543285001390307842677:(862872809603141216229351548259173,),
           862872809603141216229351548259173:(7913597246976534431,)})
F4=(7,373,38113,241033693,712915869767830510543285001390307842677)
F2={2:(3,19,31,79,8623684549),4:(11,101,191,346721,4570285651,4309650731),
    8:(3,19,31,79,163,199,56629,19333,13292677,13493899,8623684549,91289217423972133),
    10:(23,67,36653),12:(1249,)}


def run(e,j,es,scan):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    q=OWN[1];assert sigma(P,1)==2*3*29*967*q;f=P1PART[e]
    assert all(prime(p) and sigma(q,e)%p==0 for p in f) and prime(j)
    assert j in f or (e==2 and j in (2890091,34695907))
    v=scope(6)|{P:1};assert exponents(v,q,auth=prime)==(1,*AX[1]);v[q]=e
    key=[18,6,P,1,q,e];h=tuple(Scope.factors(6))+hints_for(1)+f;s0=support(v,h,auth=prime)
    assert not s0['closed'];bans=s0['bans'] if e==2 else ()
    c,t,a=exponents(v,j,bans,auth=prime);assert c>0 and all(k%2==0 for k in a)
    es=es or list(reversed(a));assert len(es)==len(set(es)) and set(es)<=set(a)
    out=[]
    for k in es:
        rr=v|{j:k};x=key+[j,k];g=h
        if e==4 and j==P1PART[4][-1] and k==2:
            assert sigma(j,k)==prod(F4) and all(prime(p) for p in F4);g+=F4
        if e==2 and j==34695907:
            ff=F2.get(k,());assert all(prime(p) and sigma(j,k)%p==0 for p in ff);g+=ff
        s=support(rr,g,auth=prime)
        if not scan or s['closed']:z=dict(scope=x,closed=s['closed'],support=s)
        else:z=price(rr,g,x,(T,S,P,q,j))
        assert z['scope']==x;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=key,owner=j,strict_naked_tail=t,initial=a,excluded=cut,remaining=sorted(set(a)-set(cut)),closed=set(cut)==set(a),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('q',type=int);p.add_argument('j',type=int);p.add_argument('e',type=int,nargs='*');p.add_argument('--price',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.q,a.j,a.e,a.price),sort_keys=True))
