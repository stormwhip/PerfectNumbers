"""Double-positive coordinates: exclude individual enormous q by their full small order."""
from math import gcd,isqrt
from functools import cache
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent;B=10**2400;P,S=31,3229
A=(P**269-1)//(30*S);C=(S**103-1)//3228;X=P**268*S**102;L=X*A*C
# Lead's EMIT-SQUARE, independently checked in V/HeadCheck.py at roughness 10^11.
Q0=10**598-1
MIN=10**550
assert MIN>max(A,C) and 3*B<2*L*MIN**2 and MIN>6000
@cache
def primes(d):return tuple(z for z in range(2,d+1) if d%z==0 and all(z%j for j in range(2,isqrt(z)+1)))

def blocked(q):
    # Conditional on q prime. If Fermat fails, exclude instead. Only internal can emit this large q.
    if pow(2,q-1,q)!=1:return True
    cap=(B//q//X).bit_length()//26+2  # r>10^8>2^26, X, r^h and q all disjoint
    for d in range(3,cap+2,2):
        if (q-1)%d:continue
        for a in range(2,32):
            g=pow(a,(q-1)//d,q)
            if all(pow(g,d//t,q)!=1 for t in primes(d)):break
        else:return False # no full group generator found => undecided
        u=1
        for j in range(1,d):
            u=u*g%q
            if gcd(j,d)==1 and 10**8<u<=max(A,C) and (A%u==0 or C%u==0):return False
    return True

def produce(Q,limit):
    old=[];extra=[];survive=[];tested=0
    for i in range(1,269):
        for j in range(1,102):
            m=P**i*S**j;lo=2*m-1
            if lo>Q:continue
            if lo<MIN or (4*limit+2)*m-1<=Q:continue
            def candidates():
                for k in range(1,(Q+1)//(2*m)+1,2):
                    if gcd(k,7*11*19*P*S)>1:continue
                    q=2*m*k-1
                    if any(q%t==0 for t in small):continue
                    if pow(2,q-1,q)==1:yield q
            okay=False
            for q in candidates():
                okay=True;tested+=1
                if not blocked(q):survive.append([i,j]);break
            else:
                (extra if okay else old).append([i,j])
    return dict(q_limit=str(Q),multiplier_trials=limit,already_fermat=old,order_only=extra,survive=survive,fermat_pass_tested=tested)
small=[v for v in range(3,1000,2) if all(v%t for t in range(2,isqrt(v)+1))]
if __name__=='__main__':
    assert __debug__;Q=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else Q0
    z=produce(Q,4001);f=H/'OrderSlit.json'
    if '--record' in sys.argv:f.write_text(json.dumps(z,indent=2)+'\n',encoding='utf8')
    else:assert json.loads(f.read_bytes())==z
    print('Fermat only',len(z['already_fermat']),'added vs Fermat',len(z['order_only']),'survive',len(z['survive']),'PRP tests',z['fermat_pass_tested'])
