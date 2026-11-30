"""Apply independently certified internal fractional reserve on the exact high-grid frontier."""
from pathlib import Path
from functools import cache
from math import gcd
import json,sys
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H),str(H.parent/'B')]
from Rebate import improved,getk,X,D,A,C,B,p,s,Transfer
from PowerCofactor import root
Y=p**268*s**101

def run(f,smalltax):
    assert f>=2;gs=improved();old=json.loads((H.parent/'B/Rebate.json').read_bytes())['remaining_by_exact_alpha'];out={}
    # Raise to lcm(20,f) for exact integral exponents.
    E=20*f//gcd(20,f)
    for a,rs in old.items():
        alpha=int(a);live=[]
        for i,j in rs:
            m=p**i*s**j;U=1<<((getk(gs,268-i,101-j)+15)//16)
            F=B**E*U**(E//20)//(X**E*(Y//m)**(39*E//20)); eff=(f-1)*alpha*(E//f)
            def cap(q0):
                H0=10**42 if q0>10**8 else 10**18 if q0>=200197 else 1
                # q is not in A since i>0. Can retain the full A reserve plus q^alpha.
                T=F//H0**E; return min(root(T//A**(E//f),alpha*E),root(T//D**(E//f),eff)),root(T//D**(E//f),alpha*E)
            ci0,ce0=cap(2*m-1);ci,ce=cap(10**8+1)
            def test(n):
                q=2*m*n-1;inside,outside=(ci,ce) if q>10**8 else (ci0,ce0)
                if q>inside:return 1
                if q>outside and C%q:return 0
                if gcd(n,7*11*19*p*s)>1 or any(q!=t and q%t==0 for t in Transfer.SMALL):return 0
                if pow(2,q-1,q)!=1 or any(sum(pow(q,i,t) for i in range(alpha+1))%t==0 for t in (7,11,19)):return 0
                return -1
            for n in range(1,10001,2):
                st=test(n)
                if st==1:break
                if st==-1:live.append([i,j]);break
            else:
                n=10001;q=2*m*n-1
                if q<=max(ce,min(10**8,ce0)):
                    live.append([i,j]);continue
                n+=(pow(m,-1,103)-n)%103;n+=103*(n%2==0)
                for r in range(n,n+206*10000,206):
                    st=test(r)
                    if st==1:break
                    if st==-1:live.append([i,j]);break
                else:live.append([i,j])
        out[a]=live
        print(a,len(rs),'->',len(live),flush=True)
    return dict(f=f,remaining_by_alpha=out)
if __name__=='__main__':
    assert __debug__;f=int(sys.argv[1]);z=run(f,18);path=H/f'ReserveGrid{f}.json'
    if '--record' in sys.argv:
        assert json.loads((H/f'Capacity{f}.json').read_bytes())['deferred']==[]
        path.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
    elif '--explore' not in sys.argv:assert z==json.loads(path.read_bytes())
