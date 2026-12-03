"""Exact cell replay for f16 h196/h192, with clipped inherited witnesses."""
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_neighbor204_replay',HERE.parent/'Neighbor204'/'Replay.py')
B=module_from_spec(spec);spec.loader.exec_module(B)
V,F,R,Q46,FACTORS=B.V,B.F,B.R,B.Q46,B.FACTORS
_historical_q46,need,ceildiv,Z11,gap_bytes=B._historical_q46,B.need,B.ceildiv,B.Z11,B.gap_bytes
HEIGHTS=(196,192)
PINS={
    196:(1143,81,698,174,7,18,17,28,22,389122),
    192:(1145,82,682,174,7,18,17,28,31,389122),
}
DIGESTS={
    196:('bf8dd66fa59498e04fd8b7bee3c1b38d39bd962c88755a2d4d4ed7b521d313b1',
         'db40f88baa39ea661aaed6e563321feabbb8903e8bf2d9924c6df41ab0d0a66c'),
    192:('5bddf22c40a5e2e436e4fbd2bc501b62763ecb843b0e31001b844b5a09f9df68',
         'a1a2423ab663e2911fa2e9ddbeb77d37da1456968df1f31e367604994dea3380'),
}


class Neighbors(B.Neighbors):
    def __init__(self,cert=None,collect=False,reuse_198=True):
        super().__init__(cert=cert,collect=collect)
        self.origins={k:208 for k in self.prior}
        for h in ((204,198) if reuse_198 else (204,)):
            archive=B.HERE/f'H{h}.json.gz'
            need(sha256(archive.read_bytes()).hexdigest()==B.DIGESTS[h][1],f'h{h} archive digest')
            for key,proof in B.parse_new(archive).items():
                if key not in self.prior:
                    self.prior[key]=proof
                    self.origins[key]=h
                    self.index[key[:3]].append(key)
        for bands in self.index.values():bands.sort(key=lambda k:k[3:])


def replay(height,tool,*,pinned=True):
    need(height in (*HEIGHTS,190),'unsupported cell')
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
        ext_first,ext_count=R._progression(lower,ext,d,M)
        need(not ext_count,f'unresolved exterior Euler window: depth={j}, count={ext_count}, first={ext_first}, cap={ext}')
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
    counts=tuple(sum(tool.origins[k]==h for k in tool.reused_208) for h in (208,204,198))
    result=(nonlinear['roots'],windows,old,supp,direct,*counts,len(tool.gaps),probes+tool.total_direct)
    if pinned:
        need(result==PINS[height],'coverage census changed')
        need(sha256(gap_bytes(tool.gaps)).hexdigest()==DIGESTS[height][0],'gap digest changed')
    if not tool.collect:
        need(pinned and tool.used_new==tool.new.keys(),'omitted or extraneous gap witness')
    return dict(zip(('nonlinear_roots','windows','h212','h210','h210_direct','h208','h204','h198','fresh','probes'),result))


def main():
    sys.set_int_max_str_digits(0)
    need(2<=len(sys.argv)<=4,'usage: Replay.py HEIGHT [receipt] or HEIGHT --gaps OUTPUT')
    height=int(sys.argv[1]);need(height in HEIGHTS,'unsupported proof height')
    if len(sys.argv)==4 and sys.argv[2]=='--gaps':
        tool=Neighbors(collect=True)
        print('DIAGNOSTIC ONLY:',replay(height,tool),flush=True)
        Path(sys.argv[3]).write_bytes(gap_bytes(tool.gaps))
    else:
        need(len(sys.argv)<=3,'usage: Replay.py HEIGHT [receipt]')
        path=Path(sys.argv[2]) if len(sys.argv)==3 else HERE/f'H{height}.json.gz'
        if len(sys.argv)==2:need(sha256(path.read_bytes()).hexdigest()==DIGESTS[height][1],'bundled receipt digest changed')
        print(f'PROVED pinned 19x46.q10.f16.h{height};',replay(height,Neighbors(cert=path)),flush=True)


if __name__=='__main__':main()
