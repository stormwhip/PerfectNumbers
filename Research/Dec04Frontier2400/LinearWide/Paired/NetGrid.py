"""Exact disjoint near/far projection of proved net costs, with location-specific Euler refund."""
from concurrent.futures import ProcessPoolExecutor
from math import gcd,isqrt
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from NetBudget import run
from Positions import A,C,P,S,require
from Band import baseline
from Coverage import original_block
B=10**2400;X=P**268*S**102;Y=X//S;D=A*C;T=10**8;R=10**11+1
SMALL={(0,0):83,(0,1):89,(1,0):86,(1,1):92,(2,0):88,(3,0):91,(4,0):94}
EMPTY={(0,2),(2,1),(5,0)}

def near():
    pts=[(i,j) for i in range(269) for j in range(102) if 2*P**i*S**j-1<=T];require(set(pts)==SMALL.keys()|EMPTY,'near scope')
    direct={}
    for i,j in sorted(EMPTY):
        m=P**i*S**j;rows=[]
        for k in range(1,(T+1)//(2*m)+1,2):
            if gcd(k,7*11*19*P*S)!=1:continue
            q=2*m*k-1
            d=next((t for t in range(2,isqrt(q)+1) if q%t==0),None)
            require(d is not None and 1<d<q,'genuine near candidate');rows.append((k,d))
        direct[i,j]=rows
    for (i,j),K in SMALL.items():
        require(X**40*D**5*(Y//(P**i*S**j))**78*10**(40*K)>B**40*2**594,'near floor')
    return direct

def arithmetic(t):
    i,j,K=t
    return [i,j,run(K,near=i>=0,euler_flow=(i,j))]

def internal_min(block,i,j):
    ell,z=(269,A) if block=='A' else (103,C)
    m=P**i*S**j
    # Internal q=1 (mod 4ell), q=-1 (mod m), including the m=1 origin.
    # Only the weakest class needed here, plus the accepted both-block floor.
    s=4*ell*m; r=1+4*ell*(-2*pow(4*ell,-1,m)%m)
    least=max(5*10**12,2*m-1)
    return least+(r-least)%s

def project(K,rebated=False):
    # Factor out the huge common comparison rather than rounding either side.
    lhs=X**40*D**5*Y**78*10**(40*K);rhs=B**40*2**(474 if rebated else 594)
    # Analytic tail: if m>=max(T+1,R) then q0=2m−1<2m, so lhs*q0^40
    # < lhs*(2m)^40. Beyond the final possible m no exterior point passes.
    threshold=max(T+1,R)+1
    mmax=threshold
    while lhs*2**40>rhs*mmax**38:mmax*=2
    m,live=baseline(); ext=set();internal={k:set() for k in ('A','C')}
    for i in range(269):
        for j in range(102):
            t=(i,j);v=P**i*S**j
            q=max(2*v-1,T+1)
            if v<mmax and lhs*q**40>rhs*v**78 and (not i*j or t in live):ext.add(t)
            for block in internal:
                if original_block(block,i,j) and lhs*internal_min(block,i,j)**35>rhs*v**78:internal[block].add(t)
    ext_direct=[]
    # For a low coordinate not already over budget, the absolute price gives
    # a finite STRICT upper on q. Check complete short exact multiplier domains;
    # one prime-like survivor means refusal (base-2 Fermat is not primality).
    from math import isqrt
    ps=tuple(t for t in range(3,1000,2) if all(t%d for d in range(3,isqrt(t)+1,2)))
    scanmax=1
    while lhs*20002**40>rhs*scanmax**38:scanmax*=2
    for i in range(269):
        for j in range(102):
            t=(i,j);v=P**i*S**j
            if v>=scanmax or t in ext or i*j and t not in live:continue
            # For q=2vk-1 with k>10000 the old lower bound is too weak for
            # this optional scan; compare at the resource endpoint first.
            if lhs*(2*v*10001-1)**40<=rhs*v**78:continue
            k0=max(1,(T+2+2*v-1)//(2*v));k0+=int(k0%2==0)
            checks=0
            for k in range(k0,10002,2):
                q=2*v*k-1
                if lhs*q**40>rhs*v**78:break
                if gcd(k,7*11*19*P*S)!=1:continue
                checks+=1
                if all(q%p for p in ps) and pow(2,q-1,q)==1:break
            else: continue
            if lhs*q**40>rhs*v**78:
                ext.add(t);ext_direct.append([i,j,checks])
    # If the exterior interval is empty, finish any remaining internal CRT windows
    # up to the exact scalar upper endpoint by honest divisibility, never primality.
    # Refuse to *credit* an over-budget or nonempty window, but leave the position open.
    sys.path.insert(0,str(HERE.parents[1]/'HighBlocks'))
    from VerifyJoint import root
    controls=[]
    bounded_internal=set(ext)|{(i,j) for i in range(64) for j in range(30) if any(original_block(k,i,j) for k in internal)}
    for i,j in sorted(bounded_internal):
        v=P**i*S**j
        if (i,j) not in ext and all(not original_block(k,i,j) or (i,j) in internal[k] or lhs*(internal_min(k,i,j)+2000000*4*ell*v)**35<=rhs*v**78 for k,ell in (('A',269),('C',103))):continue
        top=root(rhs*v**78//lhs,35)
        for block,ell,z in (('A',269,A),('C',103,C)):
            if (i,j) in internal[block] or not original_block(block,i,j):continue
            floor=internal_min(block,i,j);s=4*ell*v;upper=min(z,top);count=max(0,(upper-floor)//s+1)
            if count>2000000:continue
            if not any(z%n==0 for n in range(floor,upper+1,s)):
                controls.append([block,i,j,count]);internal[block].add((i,j))
    total={t for t in ext if all(not original_block(k,*t) or t in internal[k] for k in internal)}
    return dict(large_exterior=sorted(ext),large_A=sorted(internal['A']),large_C=sorted(internal['C']),internal_direct=controls,exterior_direct=ext_direct,whole=sorted(total))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--K',type=int,default=83);parser.add_argument('--prove',action='store_true');parser.add_argument('--workers',type=int,default=2);parser.add_argument('--output',type=Path);parser.add_argument('--compare',type=Path)
    a=parser.parse_args();require(__debug__ and 1<=a.K<=250,'scope');z=dict(near_direct=[[i,j,r]for (i,j),r in near().items()],far_K=a.K,near=[[i,j,k]for (i,j),k in sorted(SMALL.items())],projection=project(a.K))
    if a.prove:
        tasks=[(-1,-1,a.K)]+[(i,j,k) for (i,j),k in sorted(SMALL.items())]
        with ProcessPoolExecutor(a.workers) as pool:z['arithmetic']=list(pool.map(arithmetic,tasks))
    else:require(not a.output,'do not record without arithmetic')
    text=json.dumps(z,sort_keys=True,indent=1)+'\n'
    if a.compare:
        expected=json.loads(a.compare.read_bytes());got=json.loads(text)
        if not a.prove:expected.pop('arithmetic')
        require(expected==got,'receipt differs')
    if a.output:
        with a.output.open('x',encoding='ascii',newline='\n') as f:f.write(text)
    print('PASS' if a.prove else 'SET',a.K,'whole',z['projection']['whole'],flush=True)

if __name__=='__main__': main()
