"""One-mother decomposition for any ordinary predecessor of the exterior Euler base."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Ordinary import *

def run(i):
    assert 18<=i<=33
    Q=2*t**i-1;K=p**3*s;den=3*B;num=2*X*H*Q**2*K
    # Inbound from p or s? Their powers only have one common copy with H.
    named=[z for z,paid in ((p,p**4),(s,s**2)) if num<=den*paid]
    # r different from named bases: H*r^h/r^c and BOTH paid extras disjoint.
    floor=(num+den-1)//den
    # c=1, h even >=2, so r^(h-1) >= sqrt(2Q/3). c=0 corresponding full source.
    one=2*Q*(X*H*Q*K)**2<=3*B**2
    return named,floor,one
if __name__=='__main__':
    for i in range(18,34):
        n,f,one=run(i); Q=2*t**i-1
        need=next(j for j in range(52-i) if X*H*Q*p**3*s*t**(2*(51-i-j))<=B)
        assert need>14
        print(i,'named',n,'overlap_floor_digits',len(str(f)),'c1_possible',one,'internal valuation needed',need)
