"""Root 19x276: a uniform anonymous Euler-exterior certificate for all four fibers."""
from pathlib import Path
import sys,json,gzip
from math import gcd,isqrt
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SmallRoots import BASE,table
p=19;t=1176672733; u=1109; C=(p**277-1)//(18*t*u);B=10**2400
assert __debug__ and C*t*u*18==p**277-1 and gcd(C,p*t*u*277)==1 and all(t%k for k in range(2,isqrt(t)+1))

def run(disc):
    # q=1 mod 4,277 and q=-1 mod t^j. q in first block forces i=0 by reciprocity.
    for j,n,k,name in [(11,C,1108,'CB276'),(10,C,1108,'CB276D10'),(9,(t**29-1)//(t-1),116,'Other276')]:
        m=t**j;M=k*m;r=1+k*(-2*pow(k,-1,m)%m);path=BASE/(name+'.json.gz')
        b=table(n,M,r,None if disc else json.loads(gzip.decompress(path.read_bytes())))
        if disc:path.write_bytes(gzip.compress(json.dumps(b,separators=(',',':')).encode(),mtime=0))
        print(j,name,len(b),flush=True)
    for f in (2,8,16,28):
        h=(t**(f+1)-1)//(t-1)
        for j in range(11,f):
            qlo=2*t**j-1
            assert qlo>u and (f==28 or h//qlo<(-h)%t**j)
    # q in the second block and i>0: independent p-adic residue gap threshold by f.
    for f in (2,8,16,28):
        h=(t**(f+1)-1)//(t-1)
        cutoff=next(i for i in range(1,277) if all((h//(2*p**a-1)<(-h)%p**a or 2*p**a-1>h) and 2*p**a-1>u for a in range(i,277)))
        print(f,'axis i exterior from',cutoff)
        X=p**276*t**f;D=u*C*h
        for v in (p,t):
            while D%v==0:D//=v
        paid=0;hh=h
        while hh%p==0:paid+=1;hh//=p
        L=X*D;counts=[0,0,0];raw=[0,0,0]
        for i in range(277-paid):
            for j in range(f):
                m=p**i*t**j;Q=2*m-1
                # j>=11 uses anonymous certificate. For second mother, when f=28,j>=9 use its other table.
                if not(i or j>=10) or Q<=u:continue
                if not (i>=cutoff or (f==28 and j>=9) or h//Q<(-h)%m or Q>h):continue
                cat=0 if i*j else 1 if i else 2;raw[cat]+=1
                price=L*Q**10>2*B*m if i*j else (L*Q**9>B and L*Q**10>2*B*m*(Q**2+Q+1))
                counts[cat]+=price
        print('exterior',raw,'alpha>=5 excluded',counts)
if __name__=='__main__':run('--discover' in sys.argv)
