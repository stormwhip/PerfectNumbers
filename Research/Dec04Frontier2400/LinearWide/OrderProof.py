"""Extend the frozen order test's finite generator search, not its theorem."""
from math import gcd
from subprocess import run
from OrderSlit import A, B, C, P, S, X, primes, small


def blocked(q, stop=128):
    if pow(2,q-1,q)!=1:
        return True
    cap=(B//q//X).bit_length()//26+2
    for d in range(3,cap+2,2):
        if (q-1)%d:
            continue
        for a in range(2,stop):
            g=pow(a,(q-1)//d,q)
            if pow(g,d,q)==1 and all(pow(g,d//t,q)!=1 for t in primes(d)):
                break
        else:
            return False
        u=1
        for j in range(1,d):
            u=u*g%q
            if gcd(j,d)==1 and 10**8<u<=max(A,C) and (A%u==0 or C%u==0):
                return False
    return True


def check(ij,binary,Q):
    i,j=ij; m=P**i*S**j; maximum=Q//(2*m)
    if maximum<1:
        raise ValueError('empty candidate window')
    if binary is None:
        def scan():
            for k in range(1,maximum+1,2):
                if gcd(k,7*11*19*P*S)!=1:
                    continue
                q=2*m*k-1
                if all(q%t for t in small) and pow(2,q-1,q)==1:
                    yield k
        ks=scan()
    else:
        reply=run([binary,str(m),str(maximum)],check=True,capture_output=True,text=True,timeout=2400).stdout.splitlines()
        if not reply or reply[-1].split()!=['COMPLETE',str(maximum)]:
            raise ValueError('incomplete compiled prefilter')
        ks=list(map(int,reply[:-1]))
        if ks!=sorted(set(ks)) or not all(1<=k<=maximum and k%2 for k in ks):
            raise ValueError('bad compiled prefilter coordinates')
    count=0
    for k in ks:
        if not blocked(2*m*k-1):
            raise ValueError('unresolved coordinate',ij,k)
        count+=1
    return dict(ij=list(ij),kmax=maximum,status='excluded',fermat_survivors=count)
