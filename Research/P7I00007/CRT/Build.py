"""Exact h=58 interval and CRT census. Run without -O. No third-party modules."""
from math import gcd, prod
from pathlib import Path
import json
P=4534166740403
sat=1657512883366138664291
X=7**18*P**58
A=sum(P**j for j in range(59))//sat
D=419**2*sat**2*A  # ordinary parity at both known primes
B=10**2400
LO=10**7+1
CAP=200000

def root(n,k):
    l,h=0,1<<((n.bit_length()+k-1)//k)
    while h-l>1:
        m=(h+l)//2
        if m**k<=n:l=m
        else:h=m
    return h if h**k<=n else l

def classes(o,u):
    m=P**u; h=2
    while (a:=pow(h,(P-1)//o,P))==1:h+=1
    # Teichmueller representative; exponent preserves mod-P root and kills P-part.
    a=pow(a,P**(u-1),m)
    assert pow(a,o,m)==1 and a%P!=1
    zs=[pow(a,k,m) for k in range(1,o)]
    return sorted(z+m*((1-z)*pow(m,-1,118)%118) for z in zs)

def merge(rows):
    out=[]
    for l,h in sorted(rows):
        if out and l<=out[-1][1]+1:out[-1][1]=max(out[-1][1],h)
        else:out.append([l,h])
    return out

def scan(i,u):
    q=2*P**i-1; M=B//(X*q); gap=B//(X*D*q); ov=2*X*D*q*q*P**u//(3*B); amin=2*q*P**u//3
    # Complete enumeration of possible d>=2 and g>=2. Store each nonempty individual range.
    rows=[]; groups=[]
    m=118*P**u
    for o in (13,19):
        cs=classes(o,u); rr=[]
        for g in range(o-1,1001,2*o):
            if LO**g>M:break
            for d in range(2,103):
                if LO**d>A:break
                l=max(LO,1+root(ov,min(d,g)),1+root(amin,g)); h=min(root(M,g),root(A,d))
                if g>d:h=min(h,root(gap,g-d))
                if l<=h:rr.append([g,d,l,h])
        rows+= [[o,*x] for x in rr]; spans=merge((l,h) for g,d,l,h in rr)
        for l,h in spans:
            starts=[l+(z-l)%m for z in cs]; n=sum(max(0,1+(h-s)//m) for s in starts)
            hits=[v for s in starts for v in range(s,h+1,m) if A%v==0] if n<=CAP else None
            groups.append([o,l,h,n,hits])
    return dict(i=i,u=u,gd=rows,union=groups)

def main():
    assert (P-1)==2*13*19*15913*576791 and LO**246>B//(X*(2*P**51-1)) and LO**102>A
    assert sat*A==sum(P**j for j in range(59)) and gcd(A,419*sat)==1
    out=[scan(i,u) for i in range(51,57) for u in range(1,58-i)]
    # uniform, deliberately loose 470-candidate cover; d<=8 uses gap^(1/4) at g>=12
    i,u=51,6;q=2*P**i-1; hi=root(A,9); assert root(B//(X*D*q),4)<hi
    coarse=[]
    for o in [13,19]:
        vs=[x for z in classes(o,u) for x in range(z,hi+1,118*P**u) if x>=LO]
        coarse.append([o,len(vs),[x for x in vs if A%x==0]])
    report=dict(uniform=[LO,hi,coarse],cap=CAP,cases=out)
    Path(__file__).with_name('Certificate.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    print('uniform:',report['uniform']); print('i u nonempty-(o,g,d) union candidates tried unresolved')
    for t in out:
        groups=t['union'];print(t['i'],t['u'],len(t['gd']),len(groups),sum(x[3] for x in groups),sum(x[3] for x in groups if x[4]!=None),sum(x[4]==None or bool(x[4]) for x in groups))
if __name__=='__main__':main()
