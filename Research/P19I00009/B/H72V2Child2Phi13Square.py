"""Exact product mod m² check on the final nested h72 Phi13 windows."""
from hashlib import sha256
from math import gcd
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H72V2Child2Phi13 import compute
from H72V2Child2 import authenticated_state
from H72V4Free import compute as base


def floors(n,m,a,b):
    """Sum floor((a*i+b)/m) for 0 <= i < n, by Euclidean descent."""
    s=0
    while n:
        q,a=divmod(a,m); r,b=divmod(b,m)
        s+=q*n*(n-1)//2+r*n
        y=a*n+b
        if y<m:return s
        n,b=divmod(y,m); m,a=a,m
    return s


def run():
    assert __debug__
    prior=compute(); windows=prior['remaining']
    assert prior['scope']==[72,2,2,13] and prior['complete'] and not prior['unfinished'] and len(windows)==22
    assert sha256(json.dumps(windows,separators=(',',':')).encode()).hexdigest()=='420e0a183ff7c79d687357aa9eee18df2cb74bb22bfa23977146e85a288e9e14'
    ((_,d,Z),_),_=base(carrier=True,state=authenticated_state())[-1];assert d==13
    out=[]
    for ids,e,lo,hi,cl,ch,m in windows:
        assert 0<lo<=hi and 0<cl<=ch and (hi-lo)%m==(ch-cl)%m==0
        n=(hi-lo)//m+1; k=(ch-cl)//m+1
        delta,rem=divmod(Z-lo*cl,m)
        assert not rem and gcd(lo,m)==1 and k<=m
        inv=pow(lo,-1,m)
        a=-cl*inv%m; b=delta*inv%m
        # y≡a*x+b mod m and 0≤y<k. Count one indicator per x.
        hits=floors(n,m,a,b)-floors(n,m,a,b-k)
        assert 0<=hits<=n
        out.append([list(ids),e,n,k,hits])
    return dict(scope=[72,2,2,13],prior=len(windows),counts=out,remaining=[i for i,x in enumerate(out) if x[-1]])


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==json.loads((H/'H72V2Child2Phi13SquareReceipt.json').read_bytes())
    print(json.dumps(z,separators=(',',':')))
