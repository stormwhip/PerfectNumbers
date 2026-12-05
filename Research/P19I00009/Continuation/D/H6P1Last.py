"""Compulsory fourth owners under the last P¹/q²/j² or j⁴ options."""
import argparse,json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P1Deep import F2,P,P1PART,Scope,init,scope,sigma,prime,support,exponents,OWN,AX,price,T,S,hints_for,EV
EV.update({77895630797902657082086040604345134731:(240313048212669734541058247,),
           240313048212669734541058247:(13922933,3639537953,),
           258193722597758463285239897228722223984927:(2483157231315840497848005320632462867,),
           2483157231315840497848005320632462867:(3547907202199,27739379,)})
EXTRA={(2,4):(71,77895630797902657082086040604345134731),
       (2,6):(1592984286127947413,258193722597758463285239897228722223984927)}

J=34695907
NEXT={2:8623684549,4:4570285651}

def run(k,sel,scan):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    q=OWN[1];assert sigma(P,1)==2*3*29*967*q and sigma(q,2)==prod(P1PART[2])
    f=F2[k];assert sigma(J,k)==prod(f) and all(prime(p) for p in P1PART[2]+f)
    r=scope(6)|{P:1,q:2};h=tuple(Scope.factors(6))+hints_for(1)+P1PART[2];s=support(r,h,auth=prime)
    assert not s['closed'] and s['bans']==[5,7];assert k in exponents(r,J,s['bans'],auth=prime)[2]
    r[J]=k;h+=f;s=support(r,h,auth=prime);assert not s['closed'];A=NEXT[k]
    c,t,a=exponents(r,A,s['bans'],auth=prime);assert c==1 and all(x%2==0 for x in a)
    sel=sel or list(reversed(a));assert len(sel)==len(set(sel)) and set(sel)<=set(a)
    key=[18,6,P,1,q,2,J,k];out=[]
    for e in sel:
        x=key+[A,e];rr=r|{A:e};f=EXTRA.get((k,e),())
        assert all(prime(p) and sigma(A,e)%p==0 for p in f);g=h+f;ss=support(rr,g,auth=prime)
        if not scan or ss['closed']:z=dict(scope=x,closed=ss['closed'],support=ss)
        else:z=price(rr,g,x,(T,S,P,q,J,A))
        assert z['scope']==x;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=key,owner=A,strict_naked_tail=t,initial=a,excluded=cut,remaining=sorted(set(a)-set(cut)),closed=set(cut)==set(a),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('k',type=int,choices=NEXT);p.add_argument('e',type=int,nargs='*');p.add_argument('--price',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.k,a.e,a.price),sort_keys=True))
