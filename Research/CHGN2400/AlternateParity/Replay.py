"""Cold exact q10 f4 h270/h268/h266 cell exclusions."""
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_alternate_base',HERE.parent/'Neighbor208'/'Replay.py')
A=module_from_spec(spec);spec.loader.exec_module(A)
V,R,Q46=A.V,A.R,A.Q46

HIST={270:(58,0,1,1),268:(70,0,2,2),266:(82,0,2,2)}
PINS={270:(1228,20,26,333167154438878342495707557534963512),
      268:(1228,23,24,2607843676333246606672862474450747275025),
      266:(1228,25,25,197857945270727825383649365546388431664467033)}
TAIL=777259578265583899821005930912977777141913558680644858871
FACTORS=(1879621,1164737979791,77602552725511841,4575004750545892032421)
POCK={4575004750545892032421:(591085885083448583,)}


def prime(n):
    if n not in POCK:return V._prime(n)
    fs=POCK[n];F=prod(fs)
    return (F*F>n and (n-1)%F==0 and all(V._prime(p) for p in fs) and
            any(pow(b,n-1,n)==1 and all(gcd(pow(b,(n-1)//p,n)-1,n)==1 for p in fs)
                for b in (2,3,5,7,11)))


def replay(h):
    A.need(h in PINS,'unsupported exact cell')
    fval=4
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
    prices=[]; baseline=[]; splits=[];priced=0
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
        if rem==TAIL:
            ff=FACTORS;priced+=1
            A.need(prod(ff)==rem and len(set(ff))==len(ff) and all(prime(p) for p in ff),'unproved parity factors')
            factors.extend((p,1) for p in ff);rem=1
        if rem!=1 and rem.bit_length()<=64 and V._prime(rem):
            factors.append((rem,1));rem=1
        A.need(prod(p**v for p,v in factors)*rem==z and all(prime(p) and rem%p for p,_ in factors),'unproved parity split')
        c=prod(p for p,v in factors if v%2)*V._completion(st,rem,V.MAX_CUT,ordinary_block=True)
        prices.append(max(c,base))
        splits.extend(factors)
    A.need(priced==1,'expected certified tail exactly once')
    premium=prod(prices);old_premium=prod(baseline);old_raw=0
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
        A.need(R._progression(low,ext,d,M)[1]==0,f'unresolved linear exterior at depth {j}')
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
    hist=(len(tool.old.used),len(tool.used & tool.extra.keys()),len(tool.used & tool.direct),tool.total_direct)
    A.need(result==PINS[h] and hist==HIST[h],'exact coverage census changed')
    return dict(g=g,roots=result[0],calls=calls,total_probes=probes+tool.total_direct,
                previous_exterior=old_raw,exterior=0,history=hist,parity_factors=splits)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for h in map(int,sys.argv[1:] or ('270','268','266')):
        print(f'PROVED exact 19x46.q10.f4.h{h}:',replay(h),flush=True)
