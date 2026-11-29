"""(11,18) f=46: 42 ordinary orders, internal return and Euler tables."""
from pathlib import Path
import sys,json,gzip
from math import gcd,isqrt,prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SmallRoots import table,BASE
B=10**2400;t=(11**19-1)//10;g=14;X=11**18*t**46;H=(t**47-1)//(t-1);Z=H//2351
pr=[2,3,7,11,19,37,590077,1772893];assert __debug__ and prod(pr)*2*9==t-1
assert all(all(v%k for k in range(2,isqrt(v)+1)) for v in pr+[2351])
assert pow(g,t-1,t)==1 and all(gcd(t,pow(g,(t-1)//v,t)-1)==1 for v in pr)
assert H%2351==0 and H%2351**2 and gcd(H,X*47)==1 and 2351%4==3

def run(discover):
    j=16;m=t**j
    def certify(k,x,name):
        r=1+k*((x-1)*pow(k,-1,m)%m);M=k*m
        path=BASE/(name+'.json.gz'); b=table(Z,M,r,None if discover else json.loads(gzip.decompress(path.read_bytes())))
        if discover:path.write_bytes(gzip.compress(json.dumps(b,separators=(',',':')).encode(),mtime=0))
        return len(b)
    # Euler separately: CRT modulus 188*t^17; table for either divisor orientation.
    u=t**17;rho=1+188*(-2*pow(188,-1,u)%u)
    assert len(table(Z,188*u,rho,json.loads(gzip.decompress((BASE/'E47_17.json.gz').read_bytes()))))==16
    assert all(H//(2*t**i-1)<(-H)%t**i for i in range(24,46))
    counts={};assert 3**5099>B and all(pow(2351,k,t)!=1 for k in range(1,5101))
    for o in range(3,5100,2):
        if (t-1)%o:continue
        y=pow(pow(g,(t-1)//o,t),t**(j-1),m); x=1;d=0
        for k in range(1,o):
            x=x*y%m
            if gcd(k,o)>1:continue
            r=1+94*((x-1)*pow(94,-1,m)%m)
            if (r.bit_length()-1)*(o-1)>(B//X).bit_length() or X*r**(o-1)>B:continue
            d+=certify(94,x,'R47_%d_%d'%(o,k))
        counts[o]=d
    print('orders',len(counts),{o:n for o,n in counts.items() if n},flush=True)
    assert len(counts)==42 and sum(counts.values())==36
    forbidden=[];anonymous=[];repeated=[];z=2351
    for i in range(17,46):
        Q=2*t**i-1;num=2*X*H*Q**2*z;den=3*B
        if num>den*z*z:anonymous.append(i)
        if 2*Q*(X*H*Q*z)**2>3*B**2:repeated.append(i)
        if X*H*Q*z>B:forbidden.append(i);continue
        if i==34:
            for h in range(2,5100,2):
                if X*H*Q*z**(h-1)>B:break
                S=(z**(h+1)-1)//(z-1);assert S<Q
                for v in (11,t):
                    while S%v==0:S//=v
                fs={2:[2269,2437],4:[5,1871,3267017731]}.get(h,[])
                assert all(all(v%k for k in range(2,isqrt(v)+1)) and S%v==0 and v<Q and v not in (z,11,t) for v in fs)
                from math import lcm
                assert X*Q*lcm(H*S,z**h*prod(v**2 for v in fs))>B
            forbidden.append(i)
    assert forbidden==list(range(34,46)) and anonymous==list(range(18,46)) and repeated==list(range(24,46))
    print('Euler all exponents excluded',forbidden,'inbound anonymous >=18, repeated >=24')
if __name__=='__main__':run('--discover' in sys.argv)
