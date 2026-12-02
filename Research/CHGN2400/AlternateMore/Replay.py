"""Cold exact q10 f12 h218/h216 cell exclusions."""
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_alternate_base',HERE.parent/'Neighbor208'/'Replay.py')
A=module_from_spec(spec);spec.loader.exec_module(A)
V,R,Q46=A.V,A.R,A.Q46

HIST={214:(733,174,8,389332),276:(31,0,1,1)}
PINS={214:(12,1169,78,24,15,33965200),276:(4,1216,13,24,0,80866749)}
FACT={9415169973445670199038884833755292174310033555487102861:(92107,102219917850387811990824636930475340357519336809223), 777259578265583899821005930912977777141913558680644858871:(1879621,1164737979791,77602552725511841,4575004750545892032421)}
POCK={102219917850387811990824636930475340357519336809223:(215400851657,218360887544633),4575004750545892032421:(591085885083448583,)}


class Clipped(A.ReuseDivisors):
    def __init__(self,rows):
        super().__init__();self.rows=rows;self.used_new=set();self.gaps=[];self.cache={}

    def scan(self,z,m,r,a,b,*,limit):
        if b-a+1<=limit:
            yield from super().scan(z,m,r,a,b,limit=limit);return
        for key in sorted(k for k in self.rows if k[:3]==(z,m,r)):
            lo,hi=key[3:]
            if hi<a:continue
            if lo>b:break
            if a<lo:yield from super().scan(z,m,r,a,lo-1,limit=limit)
            if key not in self.cache:self.cache[key]=list(A.check_new(key,self.rows[key]))
            self.used_new.add(key)
            yield from (d for d in self.cache[key] if r+m*max(a,lo)<=d<=r+m*min(b,hi))
            a=max(a,hi+1)
            if a>b:return
        yield from super().scan(z,m,r,a,b,limit=limit)


def prime(n):
    if n not in POCK:return V._prime(n)
    fs=POCK[n];F=prod(fs)
    return (F*F>n and (n-1)%F==0 and all(V._prime(p) for p in fs) and
            any(pow(b,n-1,n)==1 and all(gcd(pow(b,(n-1)//p,n)-1,n)==1 for p in fs)
                for b in (2,3,5,7,11)))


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
    prices=[]; baseline=[]; splits=[]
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
        if rem in FACT:
            ff=FACT[rem]
            A.need(prod(ff)==rem and len(set(ff))==len(ff) and all(prime(p) for p in ff),'unproved parity factors')
            factors.extend((p,1) for p in ff);rem=1
        if rem!=1 and rem.bit_length()<=64 and V._prime(rem):
            factors.append((rem,1));rem=1
        A.need(prod(p**v for p,v in factors)*rem==z and all(prime(p) and rem%p for p,_ in factors),'unproved parity split')
        c=prod(p for p,v in factors if v%2)*V._completion(st,rem,V.MAX_CUT,ordinary_block=True)
        prices.append(max(c,base))
        splits.extend(factors)
    premium=prod(prices);old_premium=prod(baseline);old_raw=0
    order={}
    for z in blocks:
        if gcd(z,11*(Q46-1))==1 and pow(Q46,11,z)==1:
            A.need(V._prime(11),'order must be prime')
            order[z]=11
    A.need(order=={A.Z11:11},'changed cyclotomic order admission')
    rb,o=env['rebate'],env['exterior_rebate'];K=H**9*ar.d**8*rb.numerator*o.numerator**9//(rb.denominator*o.denominator**9)
    m=23**g;calls=probes=raw=deep_count=0
    if h==214:
        from hashlib import sha256
        archive=A.HERE/'Certificate.json.gz'
        A.need(sha256(archive.read_bytes()).hexdigest()==A.CERT_DIGEST,'h208 archive digest')
        tool=Clipped(A.parse_new(archive))
    else:tool=A.ReuseDivisors()
    for j in range(g,-1,-1):
        if not K:break
        M,d,deep=4*m,2*m-1,46*m-1;low=max(5,d)
        W=m//gcd(m,U); hi=min(ar.d,R.iroot(K,8),2*H*U-1)
        shared=min(H//W,(isqrt(1+8*H*U)-1)//2,R.iroot(K,9))
        ext=min(H//premium,shared)
        old_raw+=R._progression(low,min(H//old_premium,shared),d,M)[1]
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
    reused=len(tool.used_new) if h==214 else 0
    A.need((fval,*result[:3],reused,old_raw)==PINS[h] and not raw and hist==HIST[h],
           f'exact coverage census changed: {h}, {result}, {hist}, {old_raw}')
    return dict(g=g,roots=result[0],calls=calls,plain_probes=probes,total_probes=probes+tool.total_direct,
                exterior_raw=raw,exterior_deep=deep_count,history=hist,parity_factors=splits, h208=len(tool.used_new) if h==214 else 0)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for h in map(int,sys.argv[1:] or ('214','276')):
        print(f'PROVED exact 19x46.q10.f{PINS[h][0]}.h{h}:',replay(h),flush=True)
