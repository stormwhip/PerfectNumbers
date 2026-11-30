"""Frozen price plus exact Euler sigma divisibility and exact rational powers."""
import sys, json, time
from pathlib import Path
from math import gcd
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/'Conserved2400'/'D';sys.path.insert(0,str(OLD))
from Summary import banks,getk, X,D,A,p,s,B,Transfer,root
from functools import cache
Y=p**268*s**101
@cache
def cutoff(k,m,a,large,exterior=False):
    U=1<<((k+15)//16); V=(a+1 if (a+1)%31==0 or (a+1)%3229==0 else 1) # here all alpha <=25, LTE has zero extra
    assert V==1
    H=10**42 if large else 10**18 # NearPremium.py 18; small ordinary rows only
    # Raise the original necessary bound to the 20th power (w=39/20, f=20).
    F=B**20*U//((H*X)**20*(Y//m)**39)
    return root(F//D,20*a) if exterior else min(root(F//A,20*a),root(F//D,19*a))
def run():
    dom=list(map(tuple,json.loads((OLD/'Reserved.json').read_bytes())['remain']));gs=banks(39,20)
    out={};limits={}; cap=10000
    for a in (5,9,13,17,21,25):
        live=[];witness={}
        for i,j in dom:
            m=p**i*s**j;k=getk(gs,268-i,101-j);lim=cutoff(k,m,a,True);low=cutoff(k,m,a,False) if 2*m-1<=10**8 else lim
            ext=cutoff(k,m,a,True,True); extlow=cutoff(k,m,a,False,True) if 2*m-1<=10**8 else ext
            for n in range(1,cap+1,2):
                q=2*n*m-1
                if q>(low if q<=10**8 else lim):break
                if D%q and q>(extlow if q<=10**8 else ext):continue # exact division: wholly outside both blocks
                if gcd(n,7*11*19*p*s)>1 or any(q%d==0 for d in Transfer.SMALL):continue
                if pow(2,q-1,q)!=1:continue
                # q^a is an exact component: all odd divisors of its output divide N.
                if any(sum(pow(q,i,d) for i in range(a+1))%d==0 for d in (7,11,19)):continue
                live.append((i,j));witness[f'{i},{j}']=n;break
            else:
                # Above the exterior cutoff a hypothetical prime must divide C, hence q=1 mod 103.
                # The entire remainder is an arithmetic progression of coefficient n, m*n=1 mod 103.
                if (2*cap*m-1)>max(ext, min(10**8,extlow)):
                    n=cap+1; n+=((pow(m,-1,103)-n)%103); n+=103*(not n%2)
                    for _ in range(20000):
                        q=2*n*m-1
                        if q>(low if q<=10**8 else lim):break
                        if D%q==0:live.append((i,j));witness[f'{i},{j}']='internal';break
                        n+=206
                    else:live.append((i,j));witness[f'{i},{j}']='internal cap'
                else:live.append((i,j));witness[f'{i},{j}']='cap'
        print(a,len(live),live,flush=True);out[str(a)]=live;limits[str(a)]=witness
    return {'remaining_by_exact_alpha':out,'representative_or_cap':limits}
if __name__=='__main__':
    assert __debug__;O=run();f=HERE/'Euler.json'
    if '--record' in sys.argv:f.write_text(json.dumps(O,indent=1)+'\n',encoding='utf8')
    else:assert json.loads(json.dumps(O))==json.loads(f.read_text())
