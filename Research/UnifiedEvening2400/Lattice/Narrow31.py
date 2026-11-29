"""Below the exterior price threshold: certify only the internal interval that could fit."""
import json,gzip,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Root31 import A,C,L,B,BASE
from SmallRoots import discover,verify

def root(n,h):
    a=0;b=1<<((n.bit_length()+h-1)//h)
    while b-a>1:
        c=(b+a)//2
        if c**h<=n:a=c
        else:b=c
    return a

def run(disc):
    path=BASE/'Narrow31.json.gz';book=[] if disc else json.loads(gzip.decompress(path.read_bytes()));used=0;out=[];windows=0
    for j in range(1,102):
        for i in range(1,269):
            m=31**i*3229**j;Q=2*m-1
            if L*Q**10>2*B*m or L*(402*m)**10<=2*B*m:continue
            # q=1 mod4, q+1=2(odd)m. Test tiny multipliers, not trial divisors of C.
            for b in range(2,403,4):
                q=b*m-1
                if L*q**10>2*B*m or pow(2,q-1,q)==1:break
            if L*q**10<=2*B*m:continue
            # Any interior q^c|C: L*q^10 <= 2 B m q^c <= 2 B m C.
            hi=root(2*B*m*C//L,10);k=412;M=k*m;r=1+k*(-2*pow(k,-1,m)%m);lo=q+(r-q)%M
            while lo<=hi:
                if disc:
                    top=min(hi,lo<<45)
                    while True:
                        try:w=discover(C,M,r,lo,top);break
                        except ValueError:top=root(lo*top,2)
                    book.append([top,w])
                else:top,w=book[used]
                assert lo<=top<=hi;verify(C,M,r,lo,top,w);used+=1;lo=top+1+(r-top-1)%M
            out.append((i,j))
    assert len(book)==used and len(out)==38
    if disc:path.write_bytes(gzip.compress(json.dumps(book,separators=(',',':')).encode(),mtime=0))
    print('Narrow internal price plus uniform exterior witnesses',len(out),'new positions,',used,'one-sided windows',flush=True)
if __name__=='__main__':run('--discover' in sys.argv)
