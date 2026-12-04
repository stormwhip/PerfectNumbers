"""Finitely split strongest strictly authenticated late alternate sigma outputs."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherLate import OWN,AX,EXTRA,P,Scope,init,scope,sigma,prime,support,exponents,hints_for,T,S,Axis,Multi,price


def run(e,k,sel,scan):
    assert __debug__ and e in OWN and k in (2,4);init();Scope.O.owner_registry=lambda:prime;Axis.prime=Multi.prime=prime
    q=OWN[e];rows=scope(6)|{P:e};assert sigma(P,e)%q==0 and prime(q) and exponents(rows,q,auth=prime)==(1,*AX[e]);rows[q]=k
    f=EXTRA[e][k];assert all(prime(p) for p in f) and sigma(q,k)==prod(f);j=max(f)
    c,t,a=exponents(rows,j,auth=prime);assert c==1
    if k==4:assert (t,a)==(14,[2,4,6])
    else:assert (t,a)==((56,[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26]) if e==10 else (45,list(range(2,23,2))))
    sel=sel or list(reversed(a));assert len(sel)==len(set(sel)) and set(sel)<=set(a)
    key=[18,6,P,e,q,k];h=tuple(Scope.factors(6))+hints_for(e)+(q,)+f;out=[]
    for v in sel:
        x=key+[j,v];r=rows|{j:v}
        f1={1:(2,5,23,1045903301),5:(2,3,5,7,23,151,30241,73363,640837,4310227,50429437,1045903301,2135778361226017)}.get(v,()) if (e,k)==(10,2) else ()
        assert all(prime(p) and sigma(j,v)%p==0 for p in f1);hh=h+f1;z0=support(r,hh,auth=prime)
        if not scan or z0['closed']:z=dict(scope=x,closed=z0['closed'],support=z0)
        elif v%2:z=price(r,hh,x,(T,S,P,q,j))
        else:
            z=Axis.exact(6,((P,e),(q,k),(j,v)),h,banned=z0['bans'])
            if not z['closed']:z=Multi.mixed(6,r,h,lim=80,receivers=(T,S,j),banned=z0['bans'])
        assert z['scope']==x;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=key,owner=j,strict_naked_tail=t,initial=a,excluded=cut,remaining=sorted(set(a)-set(cut)),closed=set(cut)==set(a),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=OWN);p.add_argument('k',type=int,choices=(2,4));p.add_argument('j',type=int,nargs='*');p.add_argument('--price',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.e,a.k,a.j,a.price),sort_keys=True))
