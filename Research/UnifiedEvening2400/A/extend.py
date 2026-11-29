"""Classify every row length divisible by 223 in each of the five prefixes."""
import sys,json,math
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from extra_forest import packet,ck,transfer
from verify import row,rows,val,S

def solve(i):
    rr=rows[i];br=packet['branches'][i];tar,hh,X,L,D,cap=row(*rr);B=10**2400
    # For any h with d=223 | h+1, p^c | D; L p^(h-c) Phi_223(p)/K <= B,
    # where K is the product of target powers with admissible order or index.
    # Even if c>222, c<=h is required; multiplying by D>=p^c gives p^444 < BK/X.
    K=math.prod(q**k for q,k in zip(tar,cap) if q==223 or (q-1)%223==0)
    top=1
    while top**444*X < B*K:top*=2
    sieve=bytearray(b'\1')*top;sieve[:2]=b'\0\0'
    for d in range(2,math.isqrt(top-1)+1):
        if sieve[d]:sieve[d*d::d]=b'\0'*len(sieve[d*d::d])
    out=[];raw=[];tested=0
    for p in range(3,top,2):
        if not sieve[p] or p in tar:continue
        c=val(D,p)
        if L*p**444>B*K*p**c:continue
        H=S(p,222);Kp=math.prod(q**val(H,q) for q in tar)
        if L*p**444>B*Kp*p**c:continue
        n=223
        while L*p**(n-1)<=B*p**c:
            h=n-1;n+=223
            if h<c or (h%2 and (h%4!=1 or p%4!=1 or any(x%2 for x in hh))):continue
            s1=S(p,h);X1=X*p**h;s0=math.prod(S(q,e) for q,e in zip(tar,hh))*s1;s=s0//(1 if h%2==0 and not any(z%2 for z in hh) else 2);D1=s//math.gcd(X1,s)
            if s0>2*X1 or math.gcd(D1,X1)!=1 or X1*D1>B:continue
            raw.append([p,h]);b=transfer(br,[(p,h)]);tested+=1
            if b<=B:out.append([p,h,ck.floor10(b)])
    return dict(row=i+1,top=top,raw=raw,open=out)
if __name__=='__main__':
    for i in range(5):print(json.dumps(solve(i)),flush=True)
