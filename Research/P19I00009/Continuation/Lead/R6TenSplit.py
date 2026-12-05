"""Split v5=10 by its compulsory q=12207031 of height 4, 6, or >=12 (2,8,10 banned)."""
import argparse,json
from math import gcd
from R6ThreeCaps import check,E,P
Q=12207031;R=33899939683211028917156831;V=2014250546320891

def run(which,L=701,K=65536):
    assert __debug__ and Q==P.R.C.sigma(5,10) and E.prime(Q)
    assert E.prime(V) and (R-1)%V==0 and V**2>R and pow(2,R-1,R)==1 and gcd(pow(2,(R-1)//V,R)-1,R)==1
    Q6=87368232016235494292855682382769680247;rs=(71096148709,4894586973490212191);g=rs[0]*rs[1]
    assert 37871*Q6==P.R.C.sigma(Q,6) and g*g>Q6 and (Q6-1)%g==0 and all(E.prime(r) for r in rs) and pow(2,Q6-1,Q6)==1 and all(gcd(pow(2,(Q6-1)//r,Q6)-1,Q6)==1 for r in rs)
    old=E.prime;E.prime=lambda q:q in (R,Q6) or old(q)
    assert P.R.C.sigma(Q,4)==5*131*R and E.prime(131)
    assert {7,11}<=set(E.scope_data()['conditional_bans']) and all(P.R.C.sigma(Q,h)%p==0 for h,p in ((2,7),(8,7),(10,11)))
    rows=[]
    try:
        for label,u,e,qs in [('four',4,4,(131,R)),('six',6,6,(37871,Q6)),('tail',12,None,())]:
            if which not in ('all',label):continue
            z=check([10],L,K,[0,2000,4000,8000],Q,u,e,qs);r,=z['results'];rows.append(dict(piece=label,result=r,stats=z['stats']))
    finally:E.prime=old
    return dict(scope=[18,1,3,18,5,10],owner=Q,banned=[2,8,10],rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('which',choices=['tail','four','six','all']);p.add_argument('--L',type=int,default=701);p.add_argument('--K',type=int,default=65536);a=p.parse_args();print(json.dumps(run(a.which,a.L,a.K)),flush=True)
