"""Certificate on every multiplier of one whole price-bounded exterior cell, with actual Euler output."""
import argparse,sys,json
from math import gcd,isqrt
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetGrid import X,Y,D,B,P,S
from NetBudget import run
from Supplier import state,PS
from ExactRoot import root
from functools import cache
@cache
def extra7():return root(D**5,7)
@cache
def reserve(mode):
    from NetGrid import A,C
    if mode is False:return 1
    if mode is True or mode=='seven':return extra7()
    if mode=='five':return D**3
    if mode=='C5A7':return root(C**21*A**5,7)
    raise ValueError('unknown reserve')

def candidates(i,j,K,seven=False,limit=10000):
    M=P**i*S**j;left=X**40*D**5*(Y//M)**78*reserve(seven);right=B**40*2**474
    qtop=root(right//(left*10**(40*K)),40);upper=(qtop+1)//(2*M)
    if upper>limit:raise ArithmeticError(('open multiplier height',upper))
    for k in range(1,upper+1,2):
        q=2*M*k-1
        if gcd(k,7*11*19*P*S)>1 or any(q%t==0 for t in PS[:100]) or pow(2,q-1,q)!=1:continue
        cap=root(right//(left*q**40),40)
        yield k,q,cap

def cell(i,j,K=150):
    rows=[]
    for k,q,cap in candidates(i,j,K):
        if not state(q):rows.append([k,0]);continue
        init={};v=k
        for p in PS:
            while v%p==0:v//=p;init[p]=init.get(p,0)+1
        if v>1:init[v]=init.get(v,0)+1
        tier=len(str(cap));assert cap>=10**K and tier>K
        res=run(tier,qmin=10**58+1,prior=K,initial=init,actual_q=q,rawcap=cap);rows.append([k,res['nodes']]);print('fixed',i,j,k,rows[-1],flush=True)
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('i',type=int);p.add_argument('j',type=int);p.add_argument('--K',type=int,default=150);p.add_argument('--show',action='store_true');a=p.parse_args()
    print('candidates' if a.show else 'PASS fixed Euler',a.i,a.j,[(k,len(str(c)),str(c)[:4])for k,q,c in candidates(a.i,a.j,a.K)] if a.show else cell(a.i,a.j,a.K))
