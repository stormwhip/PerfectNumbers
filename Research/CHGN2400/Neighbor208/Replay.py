"""Exact replay and gap extraction for (19,46), q46^10, f16.h208."""
import gzip
from hashlib import sha256
import json
from math import gcd,isqrt,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
V22=HERE.parents[1]/'ProofTreeV22'
sys.path.insert(0,str(V22))
from Lattice212 import V,F,R,Q46,FACTORS,_historical_q46,need
from Lattice210 import ReuseDivisors,ceildiv

PHI11=sum(Q46**j for j in range(11))
Z11,rem=divmod(PHI11,94254617349630233)
need(rem==0,'nonintegral residual Phi11 quotient')
GAP_DIGEST='45df2fe6f9610b7a767ea5778c374b0b6d2b913f02a7ddb1bd792768da131ac9'
CERT_DIGEST='b408f9e653243a7977d8cf80af3c9e70162913ce8c5bcaab147bc65b2523bcbd'


def gap_bytes(gaps):
    return (json.dumps(gaps,separators=(',',':'))+'\n').encode('ascii')


class H208(ReuseDivisors):
    def __init__(self, cert=None, collect=False):
        super().__init__()
        self.collect=collect
        self.gaps=[]
        self.new={} if cert is None else parse_new(cert)
        self.used_new=set()

    def scan(self,z,m,r,a,b,*,limit):
        n=max(0,b-a+1)
        if n<=limit:
            yield from super().scan(z,m,r,a,b,limit=limit)
            return
        need(z==Z11 and n>450 and limit==450,'unexpected wide gap outside Phi11 residual')
        key=z,m,r,a,b
        need(key not in self.gaps,'duplicate gap')
        self.gaps.append(key)
        if self.collect:
            return
        need(key in self.new,'uncovered h208 interval')
        self.used_new.add(key)
        yield from check_new(key,self.new[key])


def parse_new(path):
    need(path.stat().st_size<=500_000,'neighbor receipt compressed limit')
    with gzip.open(path,'rb') as f: raw=f.read(2_000_001)
    need(len(raw)<=2_000_000,'neighbor receipt expansion limit')
    cert=json.loads(raw)
    need(cert['version']==1 and isinstance(cert['gaps'],list),'bad neighbor archive version')
    rows={}
    for record in cert['gaps']:
        key,proof=record
        need(isinstance(key,list) and len(key)==5 and all(type(n) is int for n in key),'bad gap key')
        z,m,r,a,b=key
        need(z==Z11 and 0<r<m and 0<=a<=b and gcd(m,r)==gcd(m,z)==1,'bad neighbor gap coordinates')
        key=tuple(key)
        need(key not in rows,'duplicate neighbor witness')
        rows[key]=proof
    return rows


def check_new(key,rows):
    # Load the dedicated parent CHGN engine explicitly, because V22 also has Verify.py.
    from importlib.util import spec_from_file_location,module_from_spec
    if not hasattr(check_new,'core'):
        spec=spec_from_file_location('_chgn_window_core',HERE.parent/'Verify.py')
        mod=module_from_spec(spec)
        spec.loader.exec_module(mod)
        check_new.core=mod
    verify_window=check_new.core.verify_window
    z,m,r,a,b=key
    need(isinstance(rows,list) and 1<=len(rows)<=4096,'bad number of gap subwindows')
    for rec in rows:
        need(isinstance(rec,list) and len(rec)==2,'invalid subwindow shape')
        hi,proof=rec
        need(type(hi) is int and a<=hi<=b,'subwindow endpoint outside gap')
        yield from verify_window(z,m,r,a,hi,proof)
        a=hi+1
    need(a==b+1,'gap coverage incomplete')


def replay(tool):
    registry,_=_historical_q46(F.REPO/'Research/Night2400/C11/DeepLeaves.json.gz')
    seed=f'V22SEED1\nbound 2400\nexact 19 46\nexact 23 208\nexact 4098026841288271 16\nexact {Q46} 10\n'
    bound,st=V._seed(seed,registry=registry)
    need(st.exact==((19,46),(23,208),(4098026841288271,16),(Q46,10)) and not st.ban and not st.present,'unexpected h208 seed')
    ar=V._arithmetic(st)
    p,w,f=23,9,9
    ex=dict(st.exact).keys()
    g=dict(st.exact)[p]-V._vp(ar.sigma,p)[0]
    C,H,U=bound//ar.x,bound//(ar.x*ar.d),ar.x//gcd(ar.x,ar.sigma)
    need(g==207 and not (ar.conflict or st.euler) and H>=1,'unexpected lattice arithmetic')
    blocks=V._block_partition(st,ar)
    env=R.measure(p,g,C,H,ar.d,blocks,ex,w,f,fixed=True)
    nonlinear=R._scaled_nonlinear(env,p,w,f)
    need(nonlinear['exterior']==0,'unresolved nonlinear Euler window')
    need(all(V._prime(q) for q in FACTORS),'unproved explicit factor')
    named,residuals=[],[]
    for z in blocks:
        for q in FACTORS:
            a,z=V._vp(z,q)
            if a:named.append((q,a))
        if z>1:residuals.append(z)
    need(named==[(111317,1)] and prod(q**a for q,a in named)*prod(residuals)==ar.d,
         'incomplete or changed factor partition')
    orders={}
    for b,e in st.exact:
        for n in (11,17):
            if (e+1)%n or not V._prime(n):continue
            phi=(b**n-1)//(b-1)
            for z in residuals:
                if phi%z==0 and z%n:
                    need(z not in orders or orders[z]==n,'ambiguous residue order')
                    orders[z]=n
    need(Z11 in residuals and orders.get(Z11)==11 and sorted(orders.values())==[11,17],
         'missing or changed residual prime-order prerequisites')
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
    result=dict(nonlinear_roots=nonlinear['roots'],windows=windows,old=old,supplement=supp,
                inherited_direct=direct,gaps=len(tool.gaps),probes=probes+tool.total_direct,named=named,
                residuals=[(z.bit_length(),orders.get(z,0)) for z in residuals])
    need((nonlinear['roots'],windows,old,supp,direct,len(tool.gaps),probes+tool.total_direct)
         ==(1120,78,731,174,8,18,389123),'historical/gap coverage pin changed')
    need(sha256(gap_bytes(tool.gaps)).hexdigest()==GAP_DIGEST,'exact gap coordinate pin changed')
    if not tool.collect:
        need(tool.used_new==tool.new.keys(),'unused new neighbor witness')
    return result


def main():
    sys.set_int_max_str_digits(0)
    if len(sys.argv)==3 and sys.argv[1]=='--gaps':
        t=H208(collect=True);print(replay(t),flush=True)
        Path(sys.argv[2]).write_bytes(gap_bytes(t.gaps))
    else:
        need(len(sys.argv)<=2,'usage: Replay.py [receipt] or --gaps [destination]')
        path=Path(sys.argv[1]) if len(sys.argv)==2 else HERE/'Certificate.json.gz'
        if len(sys.argv)==1:
            need(sha256(path.read_bytes()).hexdigest()==CERT_DIGEST,'bundled neighbor digest mismatch')
        t=H208(path)
        print('PROVED pinned 19x46.q10.f16.h208;',replay(t),flush=True)


if __name__=='__main__':main()
