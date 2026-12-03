"""Direct lower bound across the entire exterior fiber from accepted K150 and actual source proofs."""
from pathlib import Path
from math import gcd
import sys,json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Band import baseline
from FixedEuler import P,S,D,Y,X,B,extra7,root
from Supplier import PS

def floor(power,K=150,mode='seven'):
    cut=10**power; _,base=baseline();base=set(base)|{(i,0) for i in range(269)}|{(0,j) for j in range(102)}
    from NetGrid import A,C
    reserve={'seven':extra7(),'five':D**3,'C5A7':root(C**21*A**5,7)}[mode]
    out=[];n=0;den=reserve*X**40*D**5*10**(40*K);rhs=B**40*2**474
    for i,j in sorted(base):
        M=P**i*S**j
        if 2*M-1>cut:continue
        cap=root(rhs//(den*(Y//M)**78),40)
        top=(min(cut,cap)+1)//(2*M)
        if top>300000:raise ArithmeticError(('floor scope',i,j,top))
        for k in range(1,top+1,2):
            q=2*M*k-1
            if q<=10**8 or gcd(k,7*11*19*P*S)>1 or any(q%t==0 for t in PS[:100]) or pow(2,q-1,q)!=1:continue
            out.append((q,i,j,k));n+=1
    return sorted(out)
if __name__=='__main__':
    import argparse;p=argparse.ArgumentParser();p.add_argument('power',type=int);p.add_argument('--prove',action='store_true');p.add_argument('--mode',choices=('five','C5A7','seven'),default='seven');a=p.parse_args();z=floor(a.power,mode=a.mode);print('actual exterior low Euler candidates',len(z),z[:5],flush=True)
    if a.prove:
        from SourceCell import failure
        prior={(i,j,k) for i,j,ks in json.loads((HERE/'SourceCells7.json').read_bytes()) for k in ks} if a.mode=='seven' else set();extra=[]
        if a.mode=='five' and a.power==139:
            expected=json.loads((HERE/'Floor139.json').read_bytes());actual=[[i,j,k]for q,i,j,k in z]
            if len(z)!=67 or actual!=expected:raise ValueError('complete fifth 139 inventory mismatch')
        for q,i,j,k in z:
            if (i,j,k) in prior:continue
            issue=failure(q,P**i*S**j,a.mode)
            if issue:raise ValueError(('open actual Euler',q,i,j,k,issue))
            extra.append((i,j,k));print('floor-extra',i,j,k,flush=True)
        print('PASS q > 10^'+str(a.power),'total',len(z),'extra',extra,flush=True)
