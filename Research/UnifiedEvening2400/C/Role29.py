"""In the four-high Euler=29 bucket, every forced negative-class base outside
{5,29,r} must be an exact square with its own admissible incoming supply.
Use a simultaneous valuation mismatch certificate; no prime table assumption."""
from pathlib import Path
from math import gcd,prod,isqrt
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Negative31 import primes,A,C,X,B

def run():
    # ordinary 3, fourth high r; all other ordinary outside X are squares.
    # Negative divisors of sigma(29^alpha) may have been supplied in X,3,r.
    # If exponent two would already overflow, this forces the fourth high base.
    L=X*A*C; P=primes(20000);ban={7,11,19}; rows=[]; hi=0
    assert L*25*29**2001>B and X*100001**1000>B
    assert all(next(d for d in range(1,29) if pow(z,d,29)==1)==28 for z in (3,31,3229))
    for a in range(1,2000,4):
        if L*25*29**a>B:break
        hi=a; f=(29**(a+1)-1)//28; flags=[]
        for b in ban:
            if f%b==0:flags.append('forbidden');break
        if f%125==0:flags.append('5-cap')
        out=[]
        for p in P:
            if p<5 or p%3!=2 or p==29:continue
            y=f;v=0
            while y%p==0:y//=p;v+=1
            if v>=3:out.append(p)
        if len(out)>=2:flags.append('two-new-highs')
        if 5 in out:flags.append('5-cap')
        # Compulsory squares forbidden by their own output force r, even if
        # sigma(29^a) gave each prime only one layer.
        blockers=[]
        for p in P:
            if p in {2,3,5,29,31,3229}:continue
            if f%p==0 and any((p*p+p+1)%b==0 for b in ban):blockers.append(p)
        if any(z<=100000 for z in blockers+out):flags.append('high-below-source-floor')
        # distinct square recipients at most two occurrences per prime.
        # The relevant generic r>100000 is already known for this q.
        rows.append((a,sorted(set(flags)),out,blockers))
    rest=[a for a,F,_,_ in rows if not F]
    # 3 cannot be emitted by squares except positive-class rows; all possible contributors to 29 itself collapse into r.
    # r>100000 yields a hard limit for g from X*r^g<=B. r modulus for alpha costs greedily: g+1 multiple of the odd order mod 29 (1,7).
    deep=[]; cert=[]
    for a in rest:
        possible=False
        for g in range(4,1000,2):
            if X*100001**g>B:break
            n=g+1
            if n%7 and n%29:continue # order 1 pays only v29(n)
            w=n;v=0
            while w%29==0:v+=1;w//=29
            if a<=v:possible=True;break
            if n%7:continue
            # order 7, basic depth b=a-v>0 is exact. Generate all six unit roots.
            b=a-v;s=29**b; ymin=s
            u=pow(16,29**(b-1),s); assert u!=1 and pow(u,7,s)==1
            for k in range(1,7):
                t=pow(u,k,s)
                if t<100001:t+=((100001-t+s-1)//s)*s
                ymin=min(ymin,t) if ymin!=s else t
            # All possible r must also supply residual 5 if Euler delivered only one.
            if (a+1)%5 and n%5:continue
            if X*29**a*25*ymin**g<=B:possible=True;break
        if possible:deep.append(a)
        else:cert.append(a)
    return dict(max_alpha=hi,counts=dict(scanned=len(rows),survived=len(rest),after_order_price=len(deep)),remaining=rest,remaining_after_order=deep,removed_by_order=cert)
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
