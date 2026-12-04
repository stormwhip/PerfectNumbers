"""Third compulsory owners below P4/Q² or P8/R², distinct from P² receipts."""
import argparse,json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNested import P,OWN,AX,Scope,init,scope,sigma,prime,support,exponents,hints_for,price,T,S,Axis,Multi
from H6Fourth import A as AW,PART as AWPART
from H6R4Axis import F as R4F,PART as R4PART
from H6R8Axis import F as R8F,K as R8K

OUT={4:(7,127,7762618934207534007868519272044696254482577),8:(3,860337335949350011566923770580707327)}
JAX={4:(20,[1,2,4,5,6,8,9]),8:(21,[2,4,6,8,10])}
WELL={4:(R4F,R4F[-1],14,[2,4,6]),8:(R8F,R8K,7,[2])}

def context(e):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime;Axis.prime=Multi.prime=prime
    q=OWN[e];f=OUT[e];assert sigma(P,e)%q==0 and sigma(q,2)==prod(f) and all(prime(p) for p in (q,*f))
    rows=scope(6)|{P:e};assert exponents(rows,q,auth=prime)==(1,*AX[e]);rows[q]=2
    j=f[-1];tail,axis=JAX[e];assert exponents(rows,j,auth=prime)==(1,tail,axis)
    h=tuple(Scope.factors(6))+hints_for(e)+f;return q,j,tail,axis,rows,h

def run(e,ks,scan,fourth=False,rpower=2):
    if rpower==2:q,j,tail,axis,rows,h=context(e)
    else:
        assert e==8 and not fourth;init();Scope.O.owner_registry=lambda:prime;Axis.prime=Multi.prime=prime
        q=OWN[e];f,j,tail,axis=WELL[rpower];rows=scope(6)|{P:e,q:rpower}
        assert sigma(P,e)%q==0 and sigma(q,rpower)==prod(f) and all(prime(p) for p in f) and exponents(rows,j,auth=prime)==(1,tail,axis)
        h=tuple(Scope.factors(6))+hints_for(e)+f
    key=[18,6,P,e,q,rpower];fixed=((P,e),(q,rpower));prev=j
    if fourth:
        assert e==8;f=(3,79,571,771031,AW);assert sigma(j,2)==prod(f) and all(prime(p) for p in f)
        rows=rows|{j:2};h+=f;key += [j,2];fixed+=((j,2),);j=AW
        tail,axis=11,[1,2,4,5];assert exponents(rows,j,auth=prime)==(1,tail,axis)
    ks=ks or list(reversed(axis));assert len(ks)==len(set(ks)) and set(ks)<=set(axis);out=[]
    for a in ks:
        x=key+[j,a];rr=rows|{j:a};f=AWPART[a] if fourth else R4PART.get(a,()) if rpower==4 else ()
        assert all(prime(p) and sigma(j,a)%p==0 for p in f);g=h+f;s=support(rr,g,auth=prime)
        if not scan or s['closed']:z=dict(scope=x,closed=s['closed'],support=s)
        elif a%2:z=price(rr,g,x,(T,S,P,q,prev,j) if fourth else (T,S,P,q,j))
        else:
            z=Axis.exact(6,fixed+((j,a),),g,banned=s['bans'])
            if not z['closed']:z=Multi.mixed(6,rr,g,lim=80,receivers=(T,S,j),banned=s['bans'])
        assert z['scope']==x;out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(a['scope'][-1] for a in out if a['closed']);return dict(scope=key,owner=j,strict_naked_tail=tail,initial=axis,excluded=cut,remaining=sorted(set(axis)-set(cut)),closed=set(cut)==set(axis),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=JAX);p.add_argument('k',type=int,nargs='*');p.add_argument('--price',action='store_true');p.add_argument('--fourth',action='store_true');p.add_argument('--rpower',type=int,choices=(2,4,8),default=2);a=p.parse_args()
    print(json.dumps(run(a.e,a.k,a.price,a.fourth,a.rpower),sort_keys=True))
