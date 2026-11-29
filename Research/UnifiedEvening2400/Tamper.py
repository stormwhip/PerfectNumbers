"""Non-vacuous negative controls: mutate proof data and independently reject it."""
from pathlib import Path
import sys,copy,json,gzip
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H),str(H/'Hybrid'),str(H/'C')]
import PivotPrice as P
from StateReplay import replay
from Divisors import divisors
from math import gcd

def rejected(fn):
    try:fn()
    except (ValueError,KeyError,AssertionError,ArithmeticError):return
    raise AssertionError('tamper was accepted')
if __name__=='__main__':
    if not __debug__:raise ValueError('no -O')
    data=json.loads(gzip.decompress((H/'Hybrid/States.json.gz').read_bytes()));m=copy.deepcopy(data);m['trees'][0]['rows'][0][1]=275;rejected(lambda:replay(m))
    m=copy.deepcopy(data);m['trees'][0]['roots'].append(m['trees'][0]['roots'][0]);rejected(lambda:replay(m))
    m=copy.deepcopy(data);t=m['trees'][0];z=next(p for p in t['roots']+[c for c,a in t['owners']] if p>=2**64);m['ecpp'][str(z)][0][0]+=2;rejected(lambda:replay(m))
    m=copy.deepcopy(data);m['trees']=[];rejected(lambda:replay(m))
    x=json.loads((H/'PivotInputs.json').read_bytes());t=x['subjects']['11:16'][0];x['pratt'][str(t)][0]=1;assert not P.primes(x['pratt'])(t)
    # CRT: include the smallest divisor and complement 1, plus nonempty internal boxes.
    for n in range(9,501,2):
        for s in range(2,17):
            if gcd(n,s)==1:
                for r in range(1,s):
                    if gcd(r,s)==1:assert divisors(n,s,r)==[a for a in range(r,n+1,s) if n%a==0]
    # Corrected Euler price: a real prime q has nonlinear t-return while i=0.
    q=14*t+11
    from StateReplay import C
    assert q<2**64 and C.pc.prime64(q) and (q+1)%t and P.G(q,33)%t==0 and q%4==1 and 33%4==1
    # Small symmetric counterexample, direct trial certification.
    assert 61%14 and 14%61 and P.G(13,5)%61==0
    print('PASS missing domain, changed exact exponent, duplicate root, forged ECPP, invalid generator, exhaustive small divisor-class oracle and Euler nonlinear regression')
