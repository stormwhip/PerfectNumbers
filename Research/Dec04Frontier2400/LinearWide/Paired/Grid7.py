"""Exterior-only scalar projection under a separately accepted COMPLETE ordinary 1/7 reserve."""
import sys,json
from pathlib import Path
from math import gcd
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetGrid import X,D,Y,B,P,S
from Band import baseline
from Supplier import PS

def project(K,mode='seven'):
    # Scale 280 makes D exponent 40, flow 546, q exponent 280, loss 3318.
    # Every internal owner must be ordinary; apply only AFTER Internal140.
    # Exact integer ceiling of the residual rational computed only on the short
    # side of the coarse log-free budget (D^(5/7) between successive integers).
    from ExactRoot import root
    from NetGrid import A,C
    if mode=='seven':rad,degree=D**5,7
    elif mode=='five':rad,degree=D**3,1
    elif mode=='C5A7':rad,degree=C**21*A**5,7
    else:raise ValueError('unknown reserve')
    lo=root(rad,degree);assert lo**degree<=rad<(lo+1)**degree
    lhs=X**40*D**5*Y**78*10**(40*K);rhs=B**40*2**474
    m,live=baseline();universe=set(live)|{(i,0) for i in range(269)}|{(0,j) for j in range(102)}
    limit=150001;maxM=1
    while lhs*(lo+1)*(2*limit)**40>rhs*maxM**38:maxM*=2
    rows=[]
    for i,j in sorted(universe):
        M=P**i*S**j
        if M>=maxM:continue
        div=rhs*M**78
        def over(q):
            v=lhs*q**40
            if v*lo>div:return True
            if v*(lo+1)<=div:return False
            return v**degree*rad>div**degree
        if not over(2*M*limit-1):continue
        # The integer 40th root of div/(lhs*floor(D^(5/7))) gives a
        # conservative upper for k; it avoids a huge product for every k.
        top=(root(div//(lhs*lo),40)+1)//(2*M)
        for k in range(1,min(top,limit)+1,2):
            q=2*M*k-1
            if q<=10**8 or gcd(k,P*S*7*11*19)>1 or any(q%p==0 for p in PS[:90]) or pow(2,q-1,q)!=1:continue
            if not over(q):break
        else:rows.append((i,j))
    return rows
if __name__=='__main__':
    import argparse;p=argparse.ArgumentParser();p.add_argument('K',type=int,default=150,nargs='?');a=p.parse_args();rows=project(a.K);print('PASS full 1/7, exterior',a.K,len(rows),sum(i*j>0 for i,j in rows),flush=True)
