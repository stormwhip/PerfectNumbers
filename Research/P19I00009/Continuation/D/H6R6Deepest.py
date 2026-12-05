"""Sixth compulsory exponent axis only beneath exact A²/Q²/Hᵉ at R⁶."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Deep import A,P,R,Q,KEY,PART,HIGH_OUTPUT,Axis,Multi,prime,sigma,support,exponents,price,T,S,context

JAX={2:(17,[1,2,4,5,6,8]),4:(7,[1,2])}
PART={1:(67,),2:(3,134263,2700427),4:(71,),5:(3,13,67,134263,2700427)}

def run(k,selected):
    pre,H,_,v,rows,h=context(2);assert k in v
    f=HIGH_OUTPUT[k];J=f[-1];assert sigma(H,k)==prod(f) and all(prime(p) for p in f)
    r=rows|{H:k};key=pre+[H,k];tail,axis=JAX[k]
    assert exponents(r,J,auth=prime)==(1,tail,axis)
    assert len(selected)==len(set(selected)) and set(selected)<=set(axis)
    g=h+f;out=[]
    for e in selected:
        ff=PART.get(e,()) if k==2 else ();assert all(prime(q) and sigma(J,e)%q==0 for q in ff)
        u=g+ff;rr=r|{J:e};x=key+[J,e];s=support(rr,u,auth=prime)
        if s['closed']:a=dict(scope=x,closed=True,support=s)
        elif e%2:a=price(rr,u,x,(T,S,R,Q,H,J))
        else:
            a=Axis.exact(6,((P,2),(R,6),(A,2),(Q,2),(H,k),(J,e)),u,banned=s['bans'])
            if not a['closed']:a=Multi.mixed(6,rr,u,lim=100,receivers=(T,S,J),banned=s['bans'])
        assert a['scope']==x
        out.append(a);print(json.dumps(a,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(r['scope'][-1] for r in out if r['closed']);return dict(scope=key,owner=J,initial=axis,strict_naked_tail=tail,excluded=cut,remaining=sorted(set(axis)-set(cut)),closed=set(cut)==set(axis),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('k',type=int,choices=JAX);p.add_argument('e',type=int,nargs='*');a=p.parse_args()
    print(json.dumps(run(a.k,a.e),sort_keys=True))
