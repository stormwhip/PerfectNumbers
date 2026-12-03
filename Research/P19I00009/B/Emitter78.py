"""Analytic h78 preflight: authenticated peeled blocks and exterior emitter screens."""
from fractions import Fraction
from hashlib import sha256
import gzip
from itertools import product
import json
from math import gcd, isqrt, prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import E,O,R,registry,seed
from Linear import cost,divisors,part
from Prefix import open_prefixes
from PairedPrice import losses

HERE=Path(__file__).resolve().parent
T,S=R.T,R.SECOND[12]
HINTS=(17970716453,854308671269,2658631688650753,25745632823,40043070799,28476955709,36337297537,646981,4024507,369222173,20241811,18974257,1757771)


def parity_floor(z, cutoff=10001):
    if isqrt(z)**2==z:
        return 1
    return next((d for d in range(3,cutoff,2) if R.C.valuation(z,d)%2),cutoff)


def profile(rows, full):
    X,out,D=E.state(rows)
    cap=R.B//X
    owners={p:R.C.valuation(D,p) for p in sorted(set(O.primes(3000))|set(HINTS)) if D%p==0}
    assert all(O.owner_registry()(p) for p in owners)
    odd=any(e%2 for e in rows.values())
    g,k=(rows[p]-R.C.valuation(out,p) for p in (T,S))
    named,options,topup={},{},{}
    for p,c in owners.items():
        items=[]
        for e in range(c+c%2,cap.bit_length()+1,2):
            extra=p**(e-c)
            if extra>cap//D:break
            z=R.C.sigma(p,e)
            if any(R.C.valuation(z,q)+R.C.valuation(out,q)>h for q,h in rows.items()):continue
            i,u=R.C.valuation(z,T),R.C.valuation(z,S)
            val=Fraction(p**e,(T**i*S**u)**2)
            items.append((i,u,extra,z,val))
        if not items:
            return {'ordinary_at_owner_impossible':p,'fixed_euler':odd}
        named[p]=min(z[-1] for z in items);topup[p]=min(z[2] for z in items);options[p]=items
    unknown=D//prod(p**v for p,v in owners.items())
    blocks=[]
    for p,e in rows.items():
        for d in divisors(e+1)[1:]:
            z=gcd(part(p,d),unknown)
            if z>1:blocks.append((p,d,z))
    coprime=all(gcd(z,w)==1 for j,(_,_,z) in enumerate(blocks) for _,_,w in blocks[j+1:]) and prod(z for _,_,z in blocks)==unknown
    result={'fixed_euler':odd,'owners':len(owners),'gaps':[g,k], 'coprime':coprime,'blocks':[(p,d,len(str(z))-1) for p,d,z in blocks]}
    if coprime and not odd:
        result['parity']=[parity_floor(z) for _,_,z in blocks]
    if not full:
        return result
    z=cost(rows,(T,S),tuple(owners))
    if z is not None:result['ordinary_or_nonlinear_closed']=z[0]>R.B;result['generic_linear_closed']=z[1]>R.B
    if odd or not coprime:return result
    bank=losses(T,S,g,k,cap,tuple(set(rows)|owners.keys()),False)[0]
    raw=Fraction(X*(T**g*S**k)**2*prod(named.values()),bank)
    # Pay X, all named rows' prepaid valuations plus their least ordinary
    # topups, and all unpriced blocks other than the emitter's own block.
    extra_product=prod(topup.values())
    kept=X*(D//unknown)*extra_product
    parity_product=prod(result['parity'])
    Qcap=R.B//(kept*unknown*parity_product)
    named_count=0
    block_counts={str((p,d)):0 for p,d,z in blocks}
    free_count=0
    coordinates=0
    for j,v in product(range(g+1),range(k+1)):
        M=T**j*S**v
        q0=max(5,2*M-1)
        if q0>min(Qcap,int(R.B*M*M/raw)):continue
        coordinates+=1
        if any(i+j<=g and u+v<=k and q0<=min(R.B//(X*D*parity_product*(extra_product//topup[p])*extra),int(R.B*M*M*named[p]/(raw*val)),z//((-z)%M or M)) for p,ls in options.items() for i,u,extra,z,val in ls):
            named_count+=1
        lower=Fraction(2*q0*q0)*raw/(3*R.B*M*M)
        for i,u in product(range(g-j+1),range(k-v+1)):
            H=T**i*S**u
            if H<lower:continue
            if 2*q0*q0*H<3*Qcap:
                free_count+=1
            for (p,d,Z),f in zip(blocks,result['parity']):
                U=R.B//(kept*(unknown//Z)*(parity_product//f))
                if 2*q0*q0*H>=3*U:continue
                key=str((p,d))
                block_counts[key]+=1
                if 2*q0*H>3*Z and U//q0//Z<H:
                    result.setdefault('single_representative',{}).setdefault(key,0)
                    result['single_representative'][key]+=1
    return dict(result,exterior_coordinates=coordinates,named_coordinates=named_count,free_pairs=free_count,block_pairs=block_counts)


if __name__=='__main__':
    assert __debug__
    raw=gzip.decompress((HERE/'Packets/H78Graft.json.gz').read_bytes())
    assert sha256(raw).hexdigest()=='41fee418f4b6ba8a97580c7e2a42ddda7b5fa494b4a046d6f1fa39e3ccfe5919'
    prefixes=sorted(open_prefixes(json.loads(raw)['tree']))
    assert len(prefixes)==35
    rg=registry();init=seed(78);O.owner_registry=lambda:rg
    for idx,p in enumerate(prefixes):
        if len(sys.argv)>1 and (idx not in set(map(int,sys.argv[1:]))):continue
        print(json.dumps({'idx':idx,'prefix':p,**profile({**init,**dict(p)},len(sys.argv)>1)}),flush=True)
