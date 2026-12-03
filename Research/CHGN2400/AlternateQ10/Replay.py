"""Cold exact q10 f12 h218/h216 cell exclusions."""
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_alternate_base',HERE.parent/'Neighbor208'/'Replay.py')
A=module_from_spec(spec);spec.loader.exec_module(A)
V,R,Q46=A.V,A.R,A.Q46

HIST={218:(660,0,3,4),216:(733,94,7,388995)}
PINS={218:(1169,73,24,0,0),216:(1169,75,24,15,1)}


def replay(h):
    A.need(h in PINS,'unsupported exact cell')
    registry,_=A._historical_q46(A.F.REPO/'Research/Night2400/C11/DeepLeaves.json.gz')
    text=f'V22SEED1\nbound 2400\nexact 19 46\nexact 23 {h}\nexact 4098026841288271 12\nexact {Q46} 10\n'
    B,st=V._seed(text,registry=registry)
    A.need(B==10**2400 and st.exact==((19,46),(23,h),(4098026841288271,12),(Q46,10)) and not (st.ban or st.present or st.euler),'changed exact seed')
    ar=V._arithmetic(st);g=h-V._vp(ar.sigma,23)[0];C=B//ar.x;H=C//ar.d;U=ar.x//gcd(ar.x,ar.sigma)
    blocks=V._block_partition(st,ar)
    A.need(not ar.conflict and H>=1 and gcd(ar.x,ar.d)==1 and prod(blocks)==ar.d and
           all(gcd(a,b)==1 for i,a in enumerate(blocks) for b in blocks[:i]),'changed disjoint blocks')
    env=R.measure(23,g,C,H,ar.d,blocks,dict(st.exact),9,9,fixed=True)
    nl=R._scaled_nonlinear(env,23,9,9)
    A.need(nl['exterior']==0,'nonlinear exterior unresolved')
    prices=[]; splits=[]
    for z in blocks:
        rem=z; factors=[]
        for p in V._sieve(10_000):
            if rem%p==0:
                v,rem=V._vp(rem,p);factors.append((p,v))
        if rem!=1 and rem.bit_length()<=64 and V._prime(rem):
            factors.append((rem,1));rem=1
        A.need(prod(p**v for p,v in factors)*rem==z and all(V._prime(p) and rem%p for p,_ in factors),'unproved parity split')
        c=prod(p for p,v in factors if v%2)*V._completion(st,rem,V.MAX_CUT,ordinary_block=True)
        prices.append(max(c,V._completion(st,z,V.MAX_CUT,ordinary_block=True)))
        splits.extend(factors)
    premium=prod(prices)
    A.need(splits=={218:[(877,1),(7,1),(79,2)],216:[(29,1),(5336717,1),(79,1)]}[h],'changed named parity factors')
    order={}
    for z in blocks:
        if gcd(z,11*(Q46-1))==1 and pow(Q46,11,z)==1:
            A.need(V._prime(11),'order must be prime')
            order[z]=11
    A.need(order=={A.Z11:11},'changed cyclotomic order admission')
    rb,o=env['rebate'],env['exterior_rebate'];K=H**9*ar.d**8*rb.numerator*o.numerator**9//(rb.denominator*o.denominator**9)
    m=23**g;calls=probes=raw=deep_count=0
    tool=A.ReuseDivisors()
    for j in range(g,-1,-1):
        if not K:break
        M,d,deep=4*m,2*m-1,46*m-1;low=max(5,d)
        W=m//gcd(m,U); hi=min(ar.d,R.iroot(K,8),2*H*U-1)
        ext=min(H//premium,H//W,(isqrt(1+8*H*U)-1)//2,R.iroot(K,9))
        first,n=R._progression(low,ext,d,M)
        raw+=n;A.need(raw<=15,'linear exterior proof exceeds pinned scope')
        for q in range(first,first+n*M,M):
            if q%(M*23)==deep:deep_count+=1
            else:A.need(pow(2,q-1,q)!=1,'unresolved linear exterior')
        if W<=H:
            for z in blocks:
                upper=min(hi,z)
                if upper<low:continue
                q,n=R._progression(low,upper,d,M)
                c,k=R._progression(A.ceildiv(z,upper),z//low,z*pow(d,-1,M)%M,M)
                if min(n,k)<=500:
                    probes+=min(n,k)
                    candidates=(v for v in range(q,q+n*M,M) if z%v==0) if n<=k else (z//v for v in range(c,c+k*M,M) if z%v==0)
                else:
                    calls+=1;candidates=tool.divisors(z,M,d,low,upper,order.get(z,0))
                for q in candidates:
                    A.need(not (low<=q<=upper and q%M==d and q%(M*23)!=deep),'unresolved linear internal candidate')
        m//=23;K//=23**81
    result=(nl['roots'],calls,probes,raw,deep_count)
    hist=(len(tool.old.used),len(tool.used & tool.extra.keys()),len(tool.used & tool.direct),tool.total_direct)
    A.need(result==PINS[h] and hist==HIST[h],f'exact coverage census changed: {h}, {result}, {hist}')
    return dict(g=g,roots=result[0],calls=calls,plain_probes=probes,total_probes=probes+tool.total_direct,
                exterior_raw=raw,exterior_deep=deep_count,history=hist,parity_factors=splits)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for h in map(int,sys.argv[1:] or ('218','216')):
        print(f'PROVED exact 19x46.q10.f12.h{h}:',replay(h),flush=True)
