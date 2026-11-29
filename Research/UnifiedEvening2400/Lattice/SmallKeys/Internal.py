"""3x12 three terminal mothers: constrain all possible ordinary target orders."""
import sys,json,gzip
from pathlib import Path
from math import gcd,isqrt
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
from SmallRoots import table
B=10**2400;p0=398581;q0=797161

@cache
def heights(n,d):
    a=0;b=1<<((n.bit_length()+d-1)//d)
    while b-a>1:
        m=(a+b)//2
        if m**d<=n:a=m
        else:b=m
    return a

def get(h):
    p=p0 if h!=96 else q0;X=3**12*(q0 if h!=96 else 1)*p**h;D=(p**(h+1)-1)//(p-1)
    return p,X,D

def run(h,j,disc):
    p,X,D=get(h);k=2*(h+1);m=p**j;M=k*m;g=2 if p==p0 else 17;cap=B//X
    assert gcd(D,k*p)==1 and h+1 in (97,103,109) and all((h+1)%l for l in range(2,isqrt(h+1)+1))
    assert all(pow(g,(p-1)//l,p)!=1 for l in (2,3,5,7,13,73)) and pow(g,p-1,p)==1
    assert p-1 in (2**2*3*5*7*13*73,2**3*3*5*7*13*73) and 3**5099>B
    orders=[]; fs=[];windows=0
    for o in range(3,5100,2):
        if (p-1)%o:continue
        orders.append(o);y=pow(pow(g,(p-1)//o,p),p**(j-1),m);r=1
        for b in range(1,o):
            r=r*y%m
            if gcd(o,b)!=1:continue
            rho=1+k*((r-1)*pow(k,-1,m)%m)
            if (rho.bit_length()-1)*(o-1)>cap.bit_length() or rho**(o-1)>cap:continue
            # full table even if exponent bounds permit only short range
            path=HERE/f'T{h}_{j}_{o}_{b}.json.gz'
            rows=table(D,M,rho,None if disc else json.loads(gzip.decompress(path.read_bytes())))
            if disc:path.write_bytes(gzip.compress(json.dumps(rows,separators=(',',':')).encode(),mtime=0))
            fs.append((o,b)); windows+=len(rows)
    print(h,j,len(orders),len(fs),windows,sorted(set(o for o,b in fs)),flush=True);return fs
if __name__=='__main__':
    for h,j in [(102,30),(108,31),(96,28)]:run(h,j,'--discover' in sys.argv)
