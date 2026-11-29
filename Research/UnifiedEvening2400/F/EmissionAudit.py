"""Second 11^16 replay: project the generator by t-power, no Newton or caller table.
Report separately masks vs paid output. Factor-sharing never charges D twice."""
from math import gcd,isqrt,prod
from fractions import Fraction
P=11; B=10**2400; t=(11**17-1)//10; g=next(h for h in range(2,100) if all(pow(h,(t-1)//q,t)!=1 for q in (2,3,11,17,61,7321,6304673)))
assert __debug__

def allowed(r):
    if r<3 or r%2==0:return False
    s=isqrt(r)
    if s*s==r:
        if s%4!=1:return False # Euler-square only
        r=s
    return r not in (7,19,P,t) and pow(2,r-1,r)==1

def table(d):
    loss={}
    for o in range(3,5101,2):
        if (t-1)%o:continue
        h=o-1; target=t**(2*d); gen=pow(g,(t-1)//o,t); m=t
        for j in range(1,d+1):
            # For roots below m, the only further lift below m is r itself.
            final=m**h>=target
            a=1
            for k in range(1,o):
                a=a*gen%m
                if gcd(k,o)!=1 or a<3 or a%2==0:continue
                if (a.bit_length()-1)*h>=target.bit_length():continue
                if a**h>=target or not allowed(a):continue
                v=j
                if final:
                    while v<d and pow(a,o,t**(v+1))==1:v+=1
                L=Fraction(t**(2*v),a**h)
                if L>1:loss[a]=max(loss.get(a,1),L)
            if final:break
            m*=t; gen=pow(gen,t,m)
            assert pow(gen,o,m)==1
    return loss

assert not table(59)
print('PASS alternative Teichmueller generator: exact admissible F=1')
for f in (52,60):
    d=f-1; H=(t**(f+1)-1)//(t-1); X=P**16*t**f
    assert gcd(H,2*P*t)==1
    # Prime f+1; every q|H has ord_q(t)=f+1, or q=f+1. The latter is absent here.
    ell=f+1;assert all(ell%k for k in range(2,isqrt(ell)+1))
    open_masks=[]
    for k in (1,5):
        row=[]
        for i in range(d+1):
            m=t**i;Q=max(5,2*m-1)
            if X*(5 if i==0 else Q**k)*t**(2*(d-i))>B:continue
            # Inside: q|H, q>=Q. For alpha=1 partition q by its residue mod 4ell*m.
            # If ell divides H, q=ell also retained if compatible with Q and CRT.
            inner=not(H//Q<(-H)%m); outer=X*H*Q**k<=B
            if inner and gcd(m,4*ell)==1:
                s=4*ell*m; r=1+4*ell*((-2*pow(4*ell,-1,m))%m); c=(H*pow(r,-1,s))%s or s
                lower=r+s*max(0,(Q-r+s-1)//s)
                inner=(lower*c<=H) or (H%ell==0 and ell>=Q and ell%4==1 and (ell+1)%m==0)
            if outer and k==1:
                # q does not divide fixed output; it also cannot divide q+1.
                # For an unfixed emitter r^h, q t^j | G(r,h) < 3r^h/2.
                # The other unfixed rows pay t^(2(d-i-j)), independent of r^h.
                outer=any(3*B>=2*X*Q**2*t**(2*(d-i)-j) for j in range(d-i+1))
            if inner or outer:row.append((i,int(inner)+2*int(outer)))
        open_masks.append(row)
    print(f,'i, mask (inside=1,outside=2):',open_masks)
    if f==60:assert open_masks==[[],[]]
