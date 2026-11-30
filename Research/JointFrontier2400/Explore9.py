"""Local exploration for exterior alpha=9 using residue-strided sieve."""
from math import prod
from pathlib import Path
from sympy import primerange,isprime,integer_nthroot
from LeadSeven import v7,A,sigma
C=10**55
def candidates(h):
    # Orders dividing 10 only 1,2. v7(length)=0. All u>=1 have q=-1 mod 7^u.
    ret={};mod=1
    while mod<10**8:
        hi=int(integer_nthroot(C*mod**2,h)[0]); start=5 if mod==1 else 2*mod-1; step=4*mod
        for q in range(start,hi+1,step):
            if not isprime(q):continue
            u=v7(q+1);S=sigma(q,h)
            if v7(S)!=u or v7(mod)!=u:continue
            if S%19 and q*S%15:ret[q]=[S,u,1,[]]
        mod*=7
    return ret
if __name__=='__main__':
    z=candidates(9);print('initial',len(z),flush=True)
    import sympy as s
    hi=max(z)
    for p in primerange(3,300000):
        if p==7 or A%p==0:continue
        # phi_2/phi_5/phi_10: solve finite-field subgroup; singular p=5 separately.
        roots={p-1}
        if p==5:roots.add(1)
        if p%5==1:
            g=pow(int(s.primitive_root(p)),(p-1)//5,p)
            for j in range(1,5):
                t=pow(g,j,p);roots.update((t,p-t))
        for a in roots:
            for q in range(a+((1-a)*pow(p,-1,4)%4)*p,hi+1,4*p):
                if q not in z:continue
                S,u,K,fs=z[q];assert S%p==0
                fs.append(p);d=v7(p*p+p+1) if p%7 in (2,4) else 0;z[q][2]*=p  # raw product; exact discount recomputed
                if q**9*z[q][2]**2>C*7**(2*(u+sum(v7(t*t+t+1) for t in fs if t%7 in (2,4)))):del z[q]
    import json
    path=Path(__file__).with_name('Explore9-live.json');path.write_text(json.dumps({str(q):fs for q,(S,u,K,fs) in z.items()}));print('left',len(z),sorted(z)[:50],flush=True)
