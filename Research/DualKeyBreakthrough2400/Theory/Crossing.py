"""Euclidean quotient line: exact division in a residue rectangle for r^a*y=Z (a=1,2)."""
from math import gcd,isqrt

def cross(Z,a,M,v,lo,hi,R,stats):
    k0=Z*pow(v,-a,M)%M;inv=pow(v,-a,M);slope=(-a*k0*pow(v,-1,M))%M;b=((Z-v**a*k0)//M)*inv%M
    # A*x+B*y = B*b mod M when A = -B*slope mod M
    forms=[(M,0),((-slope)%M,1)]
    while forms[-1][0]:
        A,B=forms[-2];C,D=forms[-1];q=A//C;forms.append((A-q*C,B-q*D))
    def checked(x):
        r=v+M*x;assert Z%r**a
    def scan(i,j):
        if i>j:return
        y0=(max(R,(Z+(v+M*j)**a-1)//(v+M*j)**a)-k0+M-1)//M;y1=(Z//(v+M*i)**a-k0)//M
        if y0>y1:return
        wx=j-i;wy=y1-y0
        # Either form is valid; locate the crossing of monotone |A| and |B| via binary search.
        lowidx=0;highidx=len(forms)-1
        while highidx-lowidx>1:
            k=(lowidx+highidx)//2;aa,bb=forms[k]
            if aa*wx>abs(bb)*wy:lowidx=k
            else:highidx=k
        A,B=min((forms[lowidx],forms[highidx]),key=lambda u:u[0]*wx+abs(u[1])*wy)
        low=A*i+min(B*y0,B*y1);high=A*j+max(B*y0,B*y1);low+=(B*b-low)%M
        if low>high:stats[0]+=1;return
        if (high-low)//M>300 and wx>300 and wy>300:
            mid=(i+j)//2;scan(i,mid);scan(mid+1,j);return
        if (high-low)//M>=25 and (A!=0 or B!=0):
            # If a true integer root exists, the polynomial must also have a root modulo every small prime.
            # For t not dividing BZ, its residue w is (A*r+B*Z/r^a-A*v-B*k0)/M. Sieve the progression in W.
            N=(high-low)//M+1;allowed=bytearray(b'\1')*N
            for t in (3,5,7,11,13,17,19,23,29,37,41,43,47,53,59,61):
                if M%t==0 or Z%t==0:continue
                inv=pow(M,-1,t);base0=((low*M+A*v+B*k0)%t);step0=M*M%t
                ok={(A*r+B*(Z%t)*pow(r,-a,t)-base0)*pow(step0,-1,t)%t for r in range(1,t)}
                for ix in set(range(t))-ok:
                    if ix<N:allowed[ix::t]=bytes(1+(N-1-ix)//t)
                if not any(allowed):break
            vals=(low+M*k for k,z in enumerate(allowed) if z)
        else:vals=range(low,high+1,M)
        for W in vals:
            stats[1]+=1
            if B==0:
                if W%A==0 and i<=W//A<=j:checked(W//A)
                continue
            if A==0:
                if W%B==0:
                    k=k0+M*(W//B)
                    if k>0 and Z%k==0:
                        r=Z//k if a==1 else isqrt(Z//k);assert not(r**a*k==Z and lo<=r<=hi and r%M==v)
                continue
            # From A*r+B*k = T, r^a*k=Z. Enumerate at most two monotone sides (integer bisection).
            T=W*M+A*v+B*k0
            def value(x):
                r=v+M*x;return (T-A*r)*r**a-B*Z
            # derivative changes sign at r=a*T/((a+1)*A); splitting at floor x suffices.
            pivot=(a*T-(a+1)*A*v)//((a+1)*A*M)
            for x0,x1 in [(i,min(j,pivot)),(max(i,pivot+1),j)]:
                if x0>x1:continue
                w=value(x0);z=value(x1)
                if w==0:checked(x0)
                if z==0:checked(x1)
                if w*z>=0:continue
                while x1-x0>1:
                    mid=(x0+x1)//2;v0=value(mid)
                    if not v0:checked(mid);break
                    if (v0>0)==(w>0):x0=mid
                    else:x1=mid
    x0=(lo-v)//M;x1=(hi-v)//M
    while x0<=x1:
        j=min(x1,max(1,2*x0+1));scan(x0,j);x0=j+1
