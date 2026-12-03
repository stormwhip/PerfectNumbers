"""Replay h186 with explicitly certified cyclotomic order restrictions."""
import gzip
from hashlib import sha256
import json
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_neighbor190_replay',HERE.parent/'Neighbor190'/'Replay.py')
S=module_from_spec(spec);spec.loader.exec_module(S)
V,F,R,Q46,FACTORS=S.V,S.F,S.R,S.Q46,S.FACTORS
_historical_q46,need,ceildiv,Z11,gap_bytes=S._historical_q46,S.need,S.ceildiv,S.Z11,S.gap_bytes
PINS={186:(1156,83,651,174,6,18,17,28,14,26,22,0,28,389121,0),
      184:(1155,84,639,174,6,18,17,28,14,26,22,28,24,389121,0)}
DIGESTS={186:('ee815ab29f33075c00de47ad1ce11cee1c715f8c20b97e768e8af5eb5667b5e1',
              '8d798e35d398d12481664e790b89fae2ffd699c3411484c4df9be8ec7db949a2'),
         184:('4dda462b99b3fd0f1f7ac726026d85b46b4303bf5cfb601c85c8cc9ded1de914',
              'cffc84dfa412c367f53a53d6c3fcbff87f6914c9972749625455218fb66c3393')}
BASELINE_TERMS={186:5_987_081_099_796,184:2_260_709_881_995_544}


def parse_new(path):
    need(path.stat().st_size<=12_000_000,'receipt compressed cap')
    with gzip.open(path,'rb') as f:raw=f.read(25_000_001)
    need(len(raw)<=25_000_000,'receipt expansion cap')
    cert=json.loads(raw)
    need(cert.get('version')==1 and isinstance(cert.get('gaps'),list) and len(cert['gaps'])<=60,
         'bad receipt format')
    rows={}
    for key,proof in cert['gaps']:
        need(isinstance(key,list) and len(key)==5 and all(type(n) is int for n in key),'bad gap key')
        z,m,r,a,b=key
        need(z==Z11 and 0<r<m and 0<=a<=b and gcd(m,r)==gcd(m,z)==1,'bad gap coordinates')
        key=tuple(key)
        need(key not in rows,'duplicate gap witness')
        rows[key]=proof
    return rows


class Neighbors(S.Neighbors):
    def __init__(self,cert=None,collect=False,*,reuse_186=False):
        super().__init__(cert=None,collect=collect)
        if cert is not None:self.new=parse_new(cert)
        sources=[(190,S.HERE,S.DIGESTS[190][1])]
        if reuse_186:sources.append((186,HERE,DIGESTS[186][1]))
        for h,root,digest in sources:
            archive=root/f'H{h}.json.gz'
            need(sha256(archive.read_bytes()).hexdigest()==digest,f'h{h} archive digest')
            for key,proof in S.S.B.parse_new(archive).items():
                if key not in self.prior:
                    self.prior[key]=proof
                    self.origins[key]=h
                    self.index[key[:3]].append(key)
        for bands in self.index.values():bands.sort(key=lambda k:k[3:])


def priced_blocks(state,blocks,certified):
    """Return independent ordinary-completion prices on coprime supports.

    Each certified key is an entire block, with its verified squarefree
    prime factorization. The cost replaces, not multiplies, that block's
    default cost; remaining blocks retain their own independent bounds.
    """
    need(set(certified)<=set(blocks),'completion proof references a false block')
    crude={z:V._completion(state,z,V.MAX_CUT,ordinary_block=True) for z in blocks}
    return prod(crude.values()),prod(z if z in certified else crude[z] for z in blocks)


def replay(height,tool,*,pinned=True,admit_new_order=True):
    need(height in (186,184) and (admit_new_order or (tool.collect and not pinned)),'unsupported cell or diagnostic mode')
    registry,_=_historical_q46(F.REPO/'Research/Night2400/C11/DeepLeaves.json.gz')
    seed=f'V22SEED1\nbound 2400\nexact 19 46\nexact 23 {height}\nexact 4098026841288271 16\nexact {Q46} 10\n'
    bound,st=V._seed(seed,registry=registry)
    need(st.exact==((19,46),(23,height),(4098026841288271,16),(Q46,10)) and not st.ban and not st.present,'unexpected seed')
    ar=V._arithmetic(st)
    p,w,f=23,9,9
    ex=dict(st.exact).keys()
    g=dict(st.exact)[p]-V._vp(ar.sigma,p)[0]
    C,H,U=bound//ar.x,bound//(ar.x*ar.d),ar.x//gcd(ar.x,ar.sigma)
    need(g==height-1 and not(ar.conflict or st.euler) and H>=1,'unexpected lattice arithmetic')
    blocks=V._block_partition(st,ar)
    need(gcd(ar.d,ar.x)==1 and prod(blocks)==ar.d and
         all(gcd(z,u)==1 for i,z in enumerate(blocks) for u in blocks[:i]),
         'unproved disjoint completion supports')
    env=R.measure(p,g,C,H,ar.d,blocks,ex,w,f,fixed=True)
    if height==184:
        spec=spec_from_file_location('_neighbor186_nonlinear',HERE/'Nonlinear184.py')
        expanded=module_from_spec(spec);spec.loader.exec_module(expanded)
        nonlinear=expanded.nonlinear(env,p,w,f,per_window=3000)
        need((nonlinear['internal'],nonlinear['windows'],nonlinear['lift_work'])==(4255,12,171831),
             'h184 nonlinear coverage changed')
    else:
        nonlinear=R._scaled_nonlinear(env,p,w,f)
    need(nonlinear['exterior']==0,'unresolved nonlinear exterior')
    need(all(V._prime(q) for q in FACTORS),'unproved explicit factor')
    named,residuals=[],[]
    for z in blocks:
        for q in FACTORS:
            a,z=V._vp(z,q)
            if a:named.append((q,a))
        if z>1:residuals.append(z)
    need(named==[(111317,1)] and prod(q**a for q,a in named)*prod(residuals)==ar.d,'changed factor partition')
    orders={}
    for b,e in st.exact:
        for n in (11,17):
            if (e+1)%n or not V._prime(n):continue
            phi=(b**n-1)//(b-1)
            for z in residuals:
                if phi%z==0 and gcd(z,n)==1:
                    need(pow(b,n,z)==1 and gcd(z,b-1)==1,'unproved order restriction')
                    if z.bit_length()==73 and not admit_new_order:continue
                    need(z not in orders or orders[z]==n,'ambiguous residue order')
                    orders[z]=n
    expected_orders=[11,17,17] if height==186 and admit_new_order else [11,17]
    need(Z11 in residuals and orders.get(Z11)==11 and sorted(orders.values())==expected_orders,'changed residual orders')
    # If q is exterior, every prime dividing D is ordinary. Price all
    # certified odd valuations in the two completely factored small blocks,
    # instead of the older one-factor-per-block supplement.
    if height==186:
        k,fs=62246266355102810647,(47527,8990239)
        small=(11*3937230404603,103*k)
        small_primes=(11,103,3937230404603)
    else:
        k,fs=5713839242138307627889538424597962861,(456581,15536656901551)
        small=(292561,1925658337781*k)
        small_primes=(292561,1925658337781)
    need(all(V._prime(t) for t in (*fs,*small_primes)),'unproved parity prime')
    need(prod(fs)**2>k and (k-1)%prod(fs)==0 and pow(2,k-1,k)==1 and
         all(gcd(pow(2,(k-1)//t,k)-1,k)==1 for t in fs),'unproved Pocklington prime')
    need(all(z in blocks for z in small) and prod(small_primes)*k==prod(small)
         and len(set((*small_primes,k)))==len(small_primes)+1,'changed proved parity blocks')
    baseline_premium,premium=priced_blocks(st,blocks,small)
    rb,o=env['rebate'],env['exterior_rebate']
    K=H**f*ar.d**(f-1)*rb.numerator*o.numerator**f//(rb.denominator*o.denominator**f)
    m=p**g
    weight=p**(w*f)
    windows=probes=0
    exterior_raw=baseline_terms=0
    def screen(q,M,deep):
        if q in ex or q%(M*p)==deep or (ar.d//q)%q==0 or R._lte._small_composite(q):return
        t=(q+1)//2;W=t//gcd(t,U)
        if W>H or gcd(W,ar.x)>1:return
        if any(pow(b,q-1,q)!=1 for b in (2,3,5,7,11) if b<q):return
        raise ValueError('unresolved internal Euler base')
    for j in range(g,-1,-1):
        if not K:break
        M,d,deep=4*m,2*m-1,2*m*p-1
        lower=max(5,d);W0=m//gcd(m,U)
        hi=min(ar.d,R.iroot(K,f-1),2*H*U-1)
        ext_shared=min(H//W0,(isqrt(1+8*H*U)-1)//2,R.iroot(K,f))
        ext=min(H//premium,ext_shared)
        baseline_terms+=R._progression(lower,min(H//baseline_premium,ext_shared),d,M)[1]
        _,ext_count=R._progression(lower,ext,d,M)
        exterior_raw+=ext_count
        need(ext_count==0,f'unresolved exterior window: depth={j}, terms={ext_count}')
        if W0<=H:
            for q,a in named:
                if a==1 and lower<=q<=hi and q%M==d:screen(q,M,deep)
            for z in residuals:
                upper=min(hi,z)
                if upper<lower:continue
                q,n=R._progression(lower,upper,d,M)
                c,k=R._progression(ceildiv(z,upper),z//lower,z*pow(d,-1,M)%M,M)
                if min(n,k)<=500:
                    probes+=min(n,k)
                    candidates=(v for v in range(q,q+n*M,M) if z%v==0) if n<=k else (z//v for v in range(c,c+k*M,M) if z%v==0)
                else:
                    windows+=1
                    candidates=tool.divisors(z,M,d,lower,upper,orders.get(z,0))
                for q in candidates:
                    if lower<=q<=upper and q%M==d:screen(q,M,deep)
        K//=weight;m//=p
    old=len(tool.old.used)
    supp=len(tool.used & tool.extra.keys())
    direct=len(tool.used & tool.direct)
    counts=tuple(sum(tool.origins[k]==h for k in tool.reused_208) for h in (208,204,198,196,192,190,186))
    result=(nonlinear['roots'],windows,old,supp,direct,*counts,len(tool.gaps),probes+tool.total_direct,exterior_raw)
    tool.baseline_terms=baseline_terms
    need(baseline_terms==BASELINE_TERMS[height],'baseline exterior count changed')
    tool.orders=orders
    tool.residuals=residuals
    if pinned:
        need(result==PINS[height],'coverage census changed')
        need(sha256(gap_bytes(tool.gaps)).hexdigest()==DIGESTS[height][0],'gap digest changed')
    if not tool.collect:
        need(pinned and DIGESTS[height][1] is not None and tool.used_new==tool.new.keys(),
             'unsealed cell or omitted/extraneous gap witness')
    return dict(zip(('nonlinear_roots','windows','h212','h210','h210_direct','h208','h204','h198','h196','h192','h190','h186','fresh','probes','exterior_raw'),result))


def main():
    sys.set_int_max_str_digits(0)
    need(2<=len(sys.argv)<=4,'usage: Replay.py HEIGHT [receipt] or HEIGHT --gaps OUTPUT')
    height=int(sys.argv[1]);need(height in (186,184),'unsupported exact height')
    if len(sys.argv)==4:
        need(sys.argv[2]=='--gaps','bad option')
        tool=Neighbors(collect=True,reuse_186=height==184)
        print('DIAGNOSTIC ONLY:',replay(height,tool,pinned=height in PINS),flush=True)
        Path(sys.argv[3]).write_bytes(gap_bytes(tool.gaps))
    else:
        need(height in PINS and DIGESTS[height][1] is not None,'unsealed height; --gaps is diagnostic only')
        path=Path(sys.argv[2]) if len(sys.argv)==3 else HERE/f'H{height}.json.gz'
        if len(sys.argv)==2:need(sha256(path.read_bytes()).hexdigest()==DIGESTS[height][1],'bundled receipt digest changed')
        print(f'PROVED pinned 19x46.q10.f16.h{height};',replay(height,Neighbors(cert=path,reuse_186=height==184)),flush=True)


if __name__=='__main__':main()
