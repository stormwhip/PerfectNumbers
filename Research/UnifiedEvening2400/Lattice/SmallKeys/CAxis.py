"""Sharpen high-Euler supply chart beyond the unknown-divisor threshold using an exact conditional interval."""
from pathlib import Path
from math import gcd
import sys,json,gzip
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from FreeEuler import *
from Powers import find,verify
from Internal import heights

def run(disc):
    p,X,D=get(96);L=X*D;path=HERE/'CAxis.json.gz';book=[] if disc else json.loads(gzip.decompress(path.read_bytes()));used=0;rows=[]
    for j in range(24,28):
        m=p**j;P=3**12*m;Q=2*m-1
        # Find the first valid alpha for which high q is impossible when exterior. This is monotone in alpha.
        alpha=next(a for a in range(1,5100,4) if L*Q**(2*a)>2*B*P)
        k=388;M=k*m;rho=1+k*(-2*pow(k,-1,m)%m)
        # c=v_q(D) can exceed alpha at the lower tested exponent only if the true exponent is larger.
        # In that case actual alpha>=c, so use 2*max(alpha,c)-c as the exponent in the price.
        for c in range(1,5101):
            bot=Q+(rho-Q)%M
            if bot**c>D:break
            top=min(heights(D,c),heights(2*B*P//L,2*max(alpha,c)-c));lo=bot
            while lo<=top:
                if disc:
                    hi=min(top,lo<<32)
                    while True:
                        try:w=find(D,c,M,rho,lo,hi);break
                        except ValueError:hi=heights(lo*hi,2)
                    book.append([hi,w])
                else:hi,w=book[used]
                assert lo<=hi<=top;verify(D,c,M,rho,lo,hi,w);used+=1;lo=hi+1+(rho-hi-1)%M
        rows.append(alpha-4)
    if disc:path.write_bytes(gzip.compress(json.dumps(book,separators=(',',':')).encode(),mtime=0))
    assert used==len(book);print('C-axis new cap j24..27',rows,'windows',used,flush=True)
if __name__=='__main__':run('--discover' in sys.argv)
