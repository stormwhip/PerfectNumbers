"""Cold exact neighbor h204 replay; historical intervals reused only by containment."""
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_neighbor208_replay',HERE.parent/'Neighbor208'/'Replay.py')
P=module_from_spec(spec);spec.loader.exec_module(P)
V,F,R,Q46,FACTORS=P.V,P.F,P.R,P.Q46,P.FACTORS
_historical_q46,need,ceildiv,Z11,gap_bytes=P._historical_q46,P.need,P.ceildiv,P.Z11,P.gap_bytes

PINS={204:(1131,79,723,174,8,18,24,389123), 198:(1142,80,706,174,7,18,37,389122)}
DIGESTS={
    204:('f01d204d4533a8b4e105fc95e2853f6bbc33a93f4192a289986578d0fd3aca81',
         '123ee5bb9312c60b7bc6a8c2728e55c2459cf67dd8ca422a1a5979922e94e6e7'),
    198:('6e82fb6f8147c43f86c9c36f2e9456c4bb51bcb2b0d80961ec94556830e47127',
         '1940675af00918969bedaa915d0dce31e38ae0ca30f62590b611597a35914ffc'),
}


def parse_new(path):
    need(path.stat().st_size<=8_000_000,'neighbor receipt compressed limit')
    with gzip.open(path,'rb') as f:raw=f.read(16_000_001)
    need(len(raw)<=16_000_000,'neighbor receipt expansion limit')
    cert=json.loads(raw)
    need(cert['version']==1 and isinstance(cert['gaps'],list) and len(cert['gaps'])<=100,'bad neighboring archive')
    rows={}
    for key,proof in cert['gaps']:
        need(isinstance(key,list) and len(key)==5 and all(type(n) is int for n in key),'bad gap key')
        z,m,r,a,b=key
        need(z==Z11 and 0<r<m and 0<=a<=b and gcd(m,r)==gcd(m,z)==1,'bad neighbor gap coordinates')
        key=tuple(key)
        need(key not in rows,'duplicate neighbor witness')
        rows[key]=proof
    return rows


class Neighbors(P.H208):
    def __init__(self,cert=None,collect=False):
        super().__init__(cert=None,collect=collect)
        if cert is not None:self.new=parse_new(cert)
        archive=P.HERE/'Certificate.json.gz'
        need(sha256(archive.read_bytes()).hexdigest()==P.CERT_DIGEST,'h208 archive digest')
        self.prior=P.parse_new(archive)
        self.index=defaultdict(list)
        for key in self.prior:self.index[key[:3]].append(key)
        for records in self.index.values(): records.sort(key=lambda k:k[3:])
        self.reused_208={}

    def scan(self,z,m,r,a,b,*,limit):
        if b-a+1<=limit:
            yield from P.ReuseDivisors.scan(self,z,m,r,a,b,limit=limit)
            return
        # Only split the current gap by the actual h208 interval overlap;
        # evaluate each inherited witness at its original coordinates.
        for key in self.index[z,m,r]:
            left,right=key[3:]
            if right<a:continue
            if left>b:break
            if a<left:yield from super().scan(z,m,r,a,left-1,limit=limit)
            if key not in self.reused_208:self.reused_208[key]=tuple(P.check_new(key,self.prior[key]))
            yield from (d for d in self.reused_208[key] if r+m*max(a,left)<=d<=r+m*min(b,right))
            a=max(a,right+1)
            if a>b:return
        yield from super().scan(z,m,r,a,b,limit=limit)


def replay(height,tool):
    need(height in PINS,'unsupported cell')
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
    env=R.measure(p,g,C,H,ar.d,blocks,ex,w,f,fixed=True)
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
                if phi%z==0 and z%n:
                    need(z not in orders or orders[z]==n,'ambiguous residue order')
                    orders[z]=n
    need(Z11 in residuals and orders.get(Z11)==11 and sorted(orders.values())==[11,17],'changed residual orders')
    premium=prod(V._completion(st,z,V.MAX_CUT,ordinary_block=True) for z in blocks)
    rb,o=env['rebate'],env['exterior_rebate']
    K=H**f*ar.d**(f-1)*rb.numerator*o.numerator**f//(rb.denominator*o.denominator**f)
    m=p**g
    weight=p**(w*f)
    windows=probes=0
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
        ext=min(H//premium,H//W0,(isqrt(1+8*H*U)-1)//2,R.iroot(K,f))
        need(R._progression(lower,ext,d,M)[1]==0,'unresolved exterior Euler window')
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
    result=(nonlinear['roots'],windows,old,supp,direct,len(tool.reused_208),len(tool.gaps),probes+tool.total_direct)
    need(result==PINS[height],'coverage census changed')
    gaps_digest=DIGESTS[height][0]
    if gaps_digest is not None:
        need(sha256(gap_bytes(tool.gaps)).hexdigest()==gaps_digest,'gap digest changed')
    if not tool.collect:
        need(tool.used_new==tool.new.keys(),'omitted or extraneous gap witness')
    return dict(zip(('nonlinear_roots','windows','h212','h210','h210_direct','h208','fresh','probes'),result))


def main():
    sys.set_int_max_str_digits(0)
    need(2<=len(sys.argv)<=4,'usage: Replay.py HEIGHT [receipt] or HEIGHT --gaps [path]')
    height=int(sys.argv[1]);need(height in PINS,'height out of scope')
    if len(sys.argv)==4 and sys.argv[2]=='--gaps':
        tool=Neighbors(collect=True);print(replay(height,tool),flush=True)
        Path(sys.argv[3]).write_bytes(gap_bytes(tool.gaps))
    else:
        need(len(sys.argv)<=3,'usage: Replay.py HEIGHT [receipt]')
        path=Path(sys.argv[2]) if len(sys.argv)==3 else HERE/f'H{height}.json.gz'
        if len(sys.argv)==2:need(sha256(path.read_bytes()).hexdigest()==DIGESTS[height][1],'bundled receipt digest changed')
        tool=Neighbors(cert=path)
        print(f'PROVED pinned 19x46.q10.f16.h{height};',replay(height,tool),flush=True)


if __name__=='__main__':main()
