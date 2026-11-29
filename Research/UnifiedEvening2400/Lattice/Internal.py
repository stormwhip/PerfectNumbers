"""Same unknown-divisor theorem for f52 Euler and ALL ordinary orders."""
import sys, json,gzip
from pathlib import Path
from math import gcd,prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SmallRoots import table,BASE
from Ordinary import B,H,p,s,t,X
Z=H//(p*s); g=5
assert __debug__ and Z*p*s==H and H%53 and gcd(X,H)==1
assert all(pow(g,(t-1)//k,t)!=1 for k in (2,3,11,17,61,7321,6304673)) and pow(g,t-1,t)==1

def run(discover):
    j=15;m=t**j
    def certify(m,r,name):
        path=BASE/(name+'.json.gz');b=table(Z,m,r,None if discover else json.loads(gzip.decompress(path.read_bytes())))
        if discover:path.write_bytes(gzip.compress(json.dumps(b,separators=(',',':')).encode(),mtime=0))
        return len(b)
    def crt(x,k):return 1+k*((x-1)*pow(k,-1,m)%m)
    if not discover:
        u=t**18;print('Euler 18',certify(212*u,1+212*(-2*pow(212,-1,u)%u),'P53_18'))
    counts={}
    for o in range(3,5100,2):
        if (t-1)%o:continue
        y=pow(pow(g,(t-1)//o,t),t**14,m);x=1;d=0
        for k in range(1,o):
            x=x*y%m
            if gcd(o,k)>1:continue
            r=crt(x,106)
            if (r.bit_length()-1)*(o-1)>(B//X).bit_length() or X*r**(o-1)>B:continue
            d+=certify(106*m,r,'O%d_%d'%(o,k))
        counts[o]=d
    assert {o for o,n in counts.items() if n}=={3};print('ordinary',counts)
if __name__=='__main__':run('--discover' in sys.argv)
