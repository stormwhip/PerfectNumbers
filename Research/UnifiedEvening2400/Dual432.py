"""Two actual target rows, disjoint effective odd orders, source-specific overlap caps."""
from functools import cache
from pathlib import Path
from math import gcd,prod
import json,sys,argparse
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
import PivotPrice as P
p,e=19,432;t=11842464881317660217;B=P.B
@cache
def excluded_root(z,b,m,Q):
    if b%4==3 and m%b==0:return True # reciprocity, q cannot divide odd-length output from b
    s=4*m;r=(2*m-1)%s
    if z<Q:return True
    c=z*pow(r,-1,s)%s
    if not c:return False
    if c*Q>z:return True
    if (c+s)*Q>z and z%c:return True
    return False

def solve(f):
    x=json.loads((H/'PivotInputs.json').read_bytes()); prime=P.primes(x['pratt']);assert prime(p) and prime(t) and P.G(p,e)%t==0
    assert gcd(p*(p-1),t*((t-1)//8))==1 and (t-1)%8==0
    X=p**e*t**f;S=P.G(p,e)*P.G(t,f);dp=e-P.vp(S,p);dt=f-P.vp(S,t); bs=P.blocks(p,e,t,f);D=prod(z for z,n,b in bs);assert D==P.strip(P.strip(S,t),p)
    tabs=[P.loss_table(s,g,d,w,{p,t}) for s,g,d,w in [(p,2,dp,2),(t,x['pratt'][str(t)][0],dt,10)]]
    F=P.correction(tabs[0],p,2,dp)*P.correction(tabs[1],t,10,dt);a,b=F.numerator,F.denominator
    @cache
    def pw(s,j):return s**j
    @cache
    def source_cap(z,n,base,s,k):
        if k==0:return True
        hmax=1;v=0
        while 3**min(hmax*s-1,5100)<=B:hmax*=s;v+=1
        if k<=v:return True
        # A true source must be an odd-order root mod s^(k-v).
        level=k-v; m=s**level
        if m*m<=z:return True
        ords=[o for o in range(3,5100,2) if (s-1)%o==0 and 3**(o-1)<=B//X]
        g=2 if s==19 else x['pratt'][str(s)][0]
        for o in ords:
            v0=pow(g,(s-1)//o,s);r0=pow(v0,s**(level-1),m);r=1
            for it in range(1,o):
                r=r*r0%m
                if gcd(it,o)!=1:continue
                if r%2 and 1<r<=z and z%r==0:return True
                c=z*pow(r,-1,m)%m
                if 0<c<=z//m and z%c==0:return True
        return False
    @cache
    def cut(z,n,base,i,j,u,v):
        # Refine internal emitter with its mother block's actual congruence.
        if not source_cap(z,n,base,p,u) or not source_cap(z,n,base,t,v):return True
        s=base; depth=(i+u if base==p else j+v)
        if not depth:return False
        W=pw(s,n*((depth+n)//n));Z=pw(s,depth);Q=2*pw(p,i)*pw(t,j)-1
        rest=D//z
        while (g:=gcd(rest,z))>1:rest//=g
        over=D//(z*rest)
        return X*D*Q*Z*min(Q,W)>=B*over*W*(W//Z+4)
    kept=[]
    for j in range(dt+1):
        for i in range(dp+1):
            m=pw(p,i)*pw(t,j);Q=max(5,2*m-1);need=pw(p,2*(dp-i))*pw(t,10*(dt-j));
            if X*Q*need*b>B*a:continue
            # Fixed outputs D and the unfixed ordinary/Euler-square geometric
            # outputs are from disjoint factors of sigma(N)/2. After stripping
            # both fixed targets from the unfixed outputs the product divides N/X.
            if X*D*need*b>B*a*pw(p,dp-i)*pw(t,dt-j):continue
            internal=any(not excluded_root(z,base,m,Q) for z,n,base in bs)
            out=X*D*Q<=B
            # Universal over higher Euler too: take only q, price square atom elsewhere.
            if out:
                out=False
                for v in range(dt-j+1):
                    n0=need//pw(t,10*v);C=2*X*Q**2*pw(t,v);R=3*B
                    # base u interval from the no-double-count price, strict endpoint.
                    lo,hi=0,dp-i+1
                    while lo<hi:
                        mid=(lo+hi)//2
                        if C*n0*b<R*a*pw(p,mid):hi=mid
                        else:lo=mid+1
                    if lo>dp-i:continue
                    for u in range(lo,dp-i+1):
                        raw=C*D*pw(p,u)
                        if raw<R:out=True;break
                        for z,n,base in bs:
                            other=D//z
                            while (g:=gcd(other,z))>1:other//=g
                            if raw*other>=R*D:continue
                            if not cut(z,n,base,i,j,u,v):out=True;break
                        if out:break
                    if out:break
            if internal or out:kept.append([i,j,int(internal)+2*int(out)])
    return kept
if __name__=='__main__':
    if not __debug__:raise ValueError('no -O')
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('f',type=int,nargs='*',default=[6,12,14,16]);args=ap.parse_args()
    for f in args.f:
        data=solve(f);print(f,len(data),data[:2],data[-2:],flush=True);file=H/'Pivots'/f'dual432-{f}.json';blob=json.dumps(data,separators=(',',':'))+'\n'
        if args.write:file.write_text(blob)
        elif json.loads(file.read_bytes())!=data:raise ValueError('coordinates differ')
