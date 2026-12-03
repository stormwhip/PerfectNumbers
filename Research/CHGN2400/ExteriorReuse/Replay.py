"""Cold exact q10 f10.h228 exclusion."""
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import json,sys
HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_alternate_base',HERE.parent/'Neighbor208'/'Replay.py')
A=module_from_spec(spec);spec.loader.exec_module(A)
V,R,Q46=A.V,A.R,A.Q46

PINS={228:(10,1181,65,388,46827371136817609320716134667202)}
HIST={228:(422,0,3,4,0)}
FACT={h:(263294751611,141193246350353947949) for h in PINS}


@lru_cache(maxsize=1)
def verified():
    path=HERE.parent/'ExteriorFactors'/'Primes.jsonl'
    A.need(path.stat().st_size<=10000,'unexpected ECPP certificate size')
    data=path.read_bytes().replace(b'\r\n',b'\n')
    A.need(sha256(data).hexdigest()=='d3f3a9aa2641fe727d9439d16139dba1e17742170b5cd217b1bf60b3fc6e932a','ECPP certificate hash')
    source=A.F.REPO/'Research/ProofTreeV22/BigPrime.py'
    spec=spec_from_file_location('_exterior_bigprime',source)
    checker=module_from_spec(spec);sys.modules[spec.name]=checker;spec.loader.exec_module(checker)
    ecs=[json.loads(line) for line in data.splitlines()]
    expected={p for fs in FACT.values() for p in fs if p>=2**64}
    A.need(expected<={rows[0][0] for rows in ecs} and
           all(checker.certify_ecpp(rows[0][0],rows) for rows in ecs),'unproved ECPP factor')
    return expected


def prime(n):
    return n in verified() if n>=2**64 else V._prime(n)


def replay(h):
    A.need(h in PINS,'unsupported exact cell')
    fval=PINS[h][0]
    registry,_=A._historical_q46(A.F.REPO/'Research/Night2400/C11/DeepLeaves.json.gz')
    text=f'V22SEED1\nbound 2400\nexact 19 46\nexact 23 {h}\nexact 4098026841288271 {fval}\nexact {Q46} 10\n'
    B,st=V._seed(text,registry=registry)
    A.need(B==10**2400 and st.exact==((19,46),(23,h),(4098026841288271,fval),(Q46,10)) and not (st.ban or st.present or st.euler),'changed exact seed')
    ar=V._arithmetic(st);g=h-V._vp(ar.sigma,23)[0];C=B//ar.x;H=C//ar.d;U=ar.x//gcd(ar.x,ar.sigma)
    blocks=V._block_partition(st,ar)
    A.need(not ar.conflict and H>=1 and gcd(ar.x,ar.d)==1 and prod(blocks)==ar.d and
           all(gcd(a,b)==1 for i,a in enumerate(blocks) for b in blocks[:i]),'changed disjoint blocks')
    env=R.measure(23,g,C,H,ar.d,blocks,dict(st.exact),9,9,fixed=True)
    nl=R._scaled_nonlinear(env,23,9,9)
    A.need(nl['exterior']==0,'nonlinear exterior unresolved')
    prices=[]; baseline=[]; splits=[];priced=0;eleven_paid=False
    for z in blocks:
        rem=z; factors=[]
        for p in V._sieve(10_000):
            if rem%p==0:
                v,rem=V._vp(rem,p);factors.append((p,v))
        base=V._completion(st,z,V.MAX_CUT,ordinary_block=True)
        if rem!=1 and rem.bit_length()<=64 and V._prime(rem):
            factors.append((rem,1));rem=1
        base_price=prod(p for p,v in factors if v%2)*V._completion(st,rem,V.MAX_CUT,ordinary_block=True)
        baseline.append(max(base,base_price))
        ff=FACT[h]
        if rem%prod(ff)==0:
            priced+=1
            for p in ff:
                e,rem=V._vp(rem,p)
                A.need(e==1 and prime(p),'unproved exact parity valuation')
                factors.append((p,e))
        if rem!=1 and rem.bit_length()<=64 and V._prime(rem):
            factors.append((rem,1));rem=1
        A.need(prod(p**v for p,v in factors)*rem==z and all(prime(p) and rem%p for p,_ in factors),'unproved parity split')
        c=prod(p for p,v in factors if v%2)*V._completion(st,rem,V.MAX_CUT,ordinary_block=True)
        price=max(c,base)
        if (11,1) in factors and price==c and price%11==0 and price%121!=0:
            eleven_paid=True
        prices.append(price)
        splits.extend(factors)
    A.need(priced==1,'expected certified extra factors exactly once')
    premium=prod(prices);old_premium=prod(baseline);old_raw=remain=satellites=0
    order={}
    for z in blocks:
        if gcd(z,11*(Q46-1))==1 and pow(Q46,11,z)==1:
            A.need(V._prime(11),'order must be prime')
            order[z]=11
    A.need(order=={A.Z11:11},'changed cyclotomic order admission')
    rb,o=env['rebate'],env['exterior_rebate'];K=H**9*ar.d**8*rb.numerator*o.numerator**9//(rb.denominator*o.denominator**9)
    m=23**g;calls=probes=0
    tool=A.ReuseDivisors()
    for j in range(g,-1,-1):
        if not K:break
        M,d,deep=4*m,2*m-1,46*m-1;low=max(5,d)
        W=m//gcd(m,U); hi=min(ar.d,R.iroot(K,8),2*H*U-1)
        shared=min(H//W,(isqrt(1+8*H*U)-1)//2,R.iroot(K,9))
        ext=min(H//premium,shared)
        old_raw+=R._progression(low,min(H//old_premium,shared),d,M)[1]
        start,count=R._progression(low,ext,d,M)
        remain+=count
        if h==228:
            A.need(remain<=896,'exterior proof cap exceeded')
            for q in range(start,start+M*count,M):
                if q%(M*23)==deep or pow(2,q-1,q)!=1:continue
                t=(q+1)//2;net=t//gcd(t,U)
                if gcd(net,ar.x)>1 or q*net>H:continue
                # Returns can overlap D. Remove the part supported on D before
                # charging the remaining required primes jointly with parity.
                outside=net
                while (gnet:=gcd(outside,ar.d))>1:outside//=gnet
                if q*premium*outside>H:continue
                satellites+=1
                A.need((j,t//m,net,outside)==(145,57,3,3),'unexpected remaining exterior candidate')
                # Euler is already q^1, and the return forces ordinary 3.
                # Raise named valuations using verified sigma factors only.
                A.need(gcd(q*ar.x*ar.d,3*13)==1 and gcd(q*ar.x,11)==1 and V._vp(ar.d,11)[0]==1,
                       'changed satellite supports')
                A.need(all(V._prime(p) for p in (3,11,13)) and
                       (3**3-1)//2==13 and (3**5-1)//2==11**2,'unproved satellite arithmetic')
                # The base price of the fully named 11-containing block pays
                # 11 exactly once beyond D, so sigma(3^4) adds another 11^2.
                A.need(eleven_paid,'11 satellite baseline mismatch')
                A.need(q*premium*min(3**6,3**2*13**2,3**4*11**2)>H,
                       'unresolved exterior 3 satellite')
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
    result=(nl['roots'],calls,probes,old_raw)
    hist=(len(tool.old.used),len(tool.used & tool.extra.keys()),len(tool.used & tool.direct),tool.total_direct,
          len(getattr(tool,'reused_208',{})))
    A.need((fval,*result)==PINS[h] and hist==HIST[h] and (remain,satellites)==(896,1),'coverage census changed')
    return dict(g=g,roots=result[0],calls=calls,total_probes=probes+tool.total_direct,
                previous_exterior=old_raw,exterior_checked=remain,satellite_cases=satellites,history=hist,parity_factors=splits, clipped=len(getattr(tool,'reused_208',{})))


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for h in map(int,sys.argv[1:] or ('228',)):
        print(f'PROVED exact 19x46.q10.f{PINS[h][0]}.h{h}:',replay(h),flush=True)
