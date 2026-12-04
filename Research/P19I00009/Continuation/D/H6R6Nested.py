"""Authenticate captive axes beneath low R^6/A heights; report strict cuts only."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Axis import A,R,P,KEY,FACT,Axis,Multi,Scope,init,scope,prime,sigma,hints_for,support,exponents,price,T,S

AX={2:(38,list(range(2,19,2))),4:(31,list(range(2,15,2))),6:(11,[1,2,4,5]),8:(17,[1,2,4,5,6,8])}
from H6Primary import EV
EV.update({3651242090970814450909:(95114152625060291,),
           173994758541532993009000475950375253227288443707032877321:(57569974605692638770282709073,),
           57569974605692638770282709073:(168918051399267166947217,),
           168918051399267166947217:(87871535040199,)})
PART={(4,2):(3,7,13,8287),(4,4):(5,11,1721,3461,16530301),(4,6):(6091,20399),
      (2,2):(3,13,61,9811,14638933,3651242090970814450909),
      (2,4):(5,1381,14461,89581301,173994758541532993009000475950375253227288443707032877321),
      (2,6):(71,105323,41352420481),(2,8):(3,13,19,61,541,9811,14638933)}

def run(e,es,scan=True,extra=True):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    b=scope(6)|{P:2,R:6,A:e};key=KEY+[A,e];f=FACT[e];Q=f[-1]
    assert prime(A) and sigma(R,6)%A==0 and sigma(P,2)%R==0
    assert sigma(A,e)==prod(f) and all(prime(q) for q in f)
    t,v=AX[e];assert exponents(b,Q,auth=prime)==(1,t,v)
    assert len(es)==len(set(es)) and set(es)<=set(v);h=tuple(Scope.factors(6))+hints_for(2)+(A,)+f
    out=[]
    for k in es:
        ff=PART.get((e,k),()) if extra else ();assert all(prime(q) and sigma(Q,k)%q==0 for q in ff)
        rows=b|{Q:k};x=key+[Q,k];g=h+ff;s=support(rows,g,auth=prime)
        if s['closed'] or not scan:a=dict(scope=x,closed=s['closed'],support=s)
        elif k%2:a=price(rows,g,x,(T,S,R,A,Q))
        else:
            a=Axis.exact(6,((P,2),(R,6),(A,e),(Q,k)),g,banned=s['bans'])
            if not a['closed']:a=Multi.mixed(6,rows,g,lim=100,receivers=(T,S,Q),banned=s['bans'])
        assert a['scope']==x
        out.append(a);print(json.dumps(a,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(a['scope'][-1] for a in out if a['closed'])
    return dict(scope=key,owner=Q,initial=v,strict_naked_tail=t,excluded=cut,remaining=sorted(set(v)-set(cut)),closed=set(cut)==set(v),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=AX);p.add_argument('k',type=int,nargs='*');p.add_argument('--support-only',action='store_true');p.add_argument('--stock',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.e,a.k,not a.support_only,not a.stock),sort_keys=True))
