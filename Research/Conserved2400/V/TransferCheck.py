"""31:268 fixed 3229^102, two positive linear Euler coordinates. Verify every arithmetic progression without early lower-q assumption."""
from EmitterCheck import p,z,A,C,X,B,R
from math import gcd,isqrt,prod

def main():
    L=X*A*C;K=10**56;H=max(A,C)
    # For either valuation c>=1: remaining factor of its block Z/r^c >= R,
    # independently the other nonsquare block costs another R; no overlap with small tax.
    Q=max(H,isqrt(3*B//(2*L)),isqrt(3*B*H//(2*L*R**2*K)))
    forbidden=31*3229*7*11*19;old=set();mass=set();extra=set();ds=[t for t in range(3,2000,2) if all(t%d for d in range(2,isqrt(t)+1))];mask=prod(ds)
    for i in range(1,269):
        for j in range(1,102):
            m=p**i*z**j
            if m>=10**645:old.add((i,j))
            q0=2*m-1
            if q0>Q:mass.add((i,j));continue
            length=(Q-q0)//(4*m)+1
            if length>4001:continue
            # q bound even if below 2000: here complete scanned progressions start much higher.
            assert q0>max(ds)
            if not any(gcd(2*k+1,forbidden)==1 and gcd(q,mask)==1 and pow(2,q-1,q)==1 for k in range(length) for q in [q0+4*k*m]):extra.add((i,j))
    print('Q floor',len(str(Q))-1,'mass/extra/old',len(mass),len(extra),len(old),'delta',len((mass|extra)-old));assert old<=mass and (len(mass),len(extra))==(2165,86)
if __name__=='__main__':
    assert __debug__;main()
