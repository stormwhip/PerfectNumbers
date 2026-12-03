"""Finite internal Euler divisor windows using the coordinate-specific net upper bound."""
import argparse,gzip,json,sys
from pathlib import Path
from math import gcd,isqrt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Positions import A,C,P,S,CHGN,require,verify_window
from NetGrid import X,D,Y,B,internal_min
sys.path.insert(0,str(HERE.parents[1]/'HighBlocks'))
from VerifyJoint import root

def parameters(K,key,i,j):
    require(type(i) is type(j) is int and 0<=i<=268 and 0<=j<=101 and (key in ('A','C')) and type(K) is int and 75<=K<=300,'bad restricted scope')
    ell,Z=(269,A) if key=='A' else (103,C);m=P**i*S**j;s=4*ell*m
    r=1+4*ell*(-2*pow(4*ell,-1,m)%m)
    require(gcd(Z,s)==gcd(r,s)==1 and 0<r<s and r%m==m-1 and r%(4*ell)==1,'bad class')
    # K is an independently proven FAR premium. Every internal q is rough.
    floor=internal_min(key,i,j);low=max(5*10**12,2*m-1)
    lhs=X**40*D**5*(Y//m)**78*10**(40*K);rhs=B**40*2**594
    top=min(Z,root(rhs//lhs,35));require(floor>=low and floor%s==r,'bad first candidate')
    # Splitting at sqrt(Z) shrinks the upper half to reciprocal divisors.
    parts=[];mid=isqrt(Z)
    for a,b,u in [(low,min(mid,top),r),((Z+top-1)//top if top else Z+1,Z//max(low,mid+1),Z*pow(r,-1,s)%s)]:
        lo=max(0,-((u-a)//s));hi=(b-u)//s
        parts.append((u,lo,hi))
    return Z,s,parts

def verify(rec):
    K,key,i,j,tables=rec;Z,s,parts=parameters(K,key,i,j)
    require(type(tables) is list and len(tables)==2,'missing side');windows=0
    for rows,(r,lo,end) in zip(tables,parts,strict=True):
        for hi,proof in rows:
            require(type(hi) is int and lo<=hi<=end,'invalid endpoint')
            require(not verify_window(Z,s,r,lo,hi,proof),'actual divisor')
            lo=hi+1;windows+=1
        require(lo>end,'uncovered tail')
    return windows

def path(K,key,i,j):return HERE/'Bounded'/f'{key}-{i:03d}-{j:03d}-K{K}.json.gz'

def discover(K,key,i,j,mh,plan=False,cap=200):
    from Discover import admissible_window,lll_proof
    Z,s,parts=parameters(K,key,i,j);rec=[K,key,i,j,[]];degrees=[]
    for r,lo,end in parts:
        rows=[];rec[-1].append(rows)
        while lo<=end:
            hi,h,u=admissible_window(Z,s,r,lo,end,mh)
            if not plan:
                proof=lll_proof(Z,s,r,lo,hi,h,u) if h else 'direct'
                require(proof is not None and not verify_window(Z,s,r,lo,hi,proof),'not certified')
            else:proof=None
            degrees.append(h);rows.append([hi,proof]);lo=hi+1
            if len(rows)>cap: return None,degrees
    if not plan:require(verify(rec)==len(degrees),'discovery vs cold')
    return rec,degrees

def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser();p.add_argument('--K',type=int,default=120);p.add_argument('--block',choices=('A','C'),default='A');p.add_argument('--i',type=int,default=0);p.add_argument('--j',type=int,nargs='+');p.add_argument('--flint-dir',type=Path);p.add_argument('--plan',action='store_true');p.add_argument('--max-h',type=int,default=12);p.add_argument('--max-windows',type=int,default=100)
    a=p.parse_args()
    if a.j:
        if a.flint_dir:sys.path.insert(0,str(a.flint_dir.resolve(strict=True)))
        for j in a.j:
            target=path(a.K,a.block,a.i,j); require(a.plan or not target.exists(),'already recorded')
            rec,ds=discover(a.K,a.block,a.i,j,a.max_h,a.plan,a.max_windows)
            print('PLAN' if a.plan else 'DISC',a.K,a.block,a.i,j,'all',rec is not None,'windows',len(ds),'max h',max(ds,default=0),flush=True)
            if a.plan:continue
            require(rec is not None,'budget: not proof');target.parent.mkdir(exist_ok=True)
            with target.open('xb') as f:f.write(gzip.compress((json.dumps(rec,separators=(',',':'))+'\n').encode('ascii'),mtime=0))
    else:
        from PacketList import rows
        for f,rec in rows():
            require(f==path(*rec[:4]),'wrong filename');print('PASS',rec[:4],verify(rec),flush=True)
if __name__=='__main__':main()
