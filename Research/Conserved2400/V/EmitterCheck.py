"""Independent (31,268;3229,102) linear-Euler global cap / 2D grid audit.
Prime-power exclusion via prime exponents and integer Newton root. Composite witnesses only.
"""
from math import gcd,isqrt,prod
p,z=31,3229;X=p**268*z**102; A=(p**269-1)//30//z; C=(z**103-1)//3228; B=10**2400; R=10**8+1

def main():
    assert gcd(A,C)==gcd(A*C,X)==1
    for block,n in [(A,269),(C,103)]:
        assert pow(2,block-1,block)!=1 and block%n and isqrt(block)**2!=block
        # All prime divisors have order n, because full Phi_n(p) contains block.
        for k in range(1,(R-2)//(2*n)+1):assert block%(1+2*k*n)
        for e in range(2,block.bit_length()):
            if R**e>block:break
            if any(e%d==0 for d in range(2,isqrt(e)+1)):continue
            a=1<<((block.bit_length()+e-1)//e)
            while True:
                b=((e-1)*a+block//a**(e-1))//e
                if b>=a:break
                a=b
            assert a**e<block<(a+1)**e
    L=X*A*C;H=max(A,C)
    # Integer thresholds: q>H, outside bound, c=1 bound, c>=2 bound.
    cut=max(H,isqrt(3*B//(2*L)),isqrt(3*B*H//(2*L*R*R)))+1
    assert 2*(L*R)**2*cut**3>3*B*B
    allk={(i,j) for i in range(1,269) for j in range(1,102)}
    new={(i,j) for i,j in allk if 2*p**i*z**j-1>=cut};old={(i,j) for i,j in allk if p**i*z**j>=10**645};assert old<=new and (len(old),len(new))==(1190,1435)
    print('first excluded q has digits',len(str(cut)),'double positive prior/current/delta',len(old),len(new),len(new-old))
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    main()
