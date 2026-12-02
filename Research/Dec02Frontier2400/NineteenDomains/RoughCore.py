"""Optional complete progression roughness check for Z=Phi13(q)."""
from AbundanceTwelve import Z,q

def rough_floor(R):
    assert R>=13 and Z%2 and Z%13
    for k in range(1,(R-1)//26+1):
        d=1+26*k
        if Z%d==0:
            return d
    return R+1

if __name__=='__main__':
    from time import monotonic
    from sys import argv
    cutoff=int(argv[1]) if len(argv)>1 else 10000000
    t=monotonic()
    print(cutoff,rough_floor(cutoff),monotonic()-t)
