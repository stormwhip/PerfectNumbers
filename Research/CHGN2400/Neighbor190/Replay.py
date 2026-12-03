"""Cold replay of exact f16.h190, including its nonempty Euler exterior."""
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from math import gcd,isqrt,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_neighbor196_replay',HERE.parent/'Neighbor196'/'Replay.py')
S=module_from_spec(spec);spec.loader.exec_module(S)
V,F,R,Q46,FACTORS=S.V,S.F,S.R,S.Q46,S.FACTORS
_historical_q46,need,ceildiv,Z11,gap_bytes=S._historical_q46,S.need,S.ceildiv,S.Z11,S.gap_bytes
PINS={190:(1145,82,674,174,6,18,17,28,14,26,22,389121,162)}
DIGESTS={190:('88304467b63c607c04d7cca014d3237a5ccaa889b0df76a50d4e4cf20021bfa2',
              'e6212e2744c34089c34cc27a4fb6a602f19ae98923cdae0648bd71b35849bb93')}
EXTERIOR_DIGEST='f8b85918a76a3a84c236e5aa37688f2a7af915a8f404a07d21fa2bfa179cad2f'


class Neighbors(S.Neighbors):
    def __init__(self,cert=None,collect=False):
        super().__init__(cert=cert,collect=collect)
        for h in (196,192):
            archive=S.HERE/f'H{h}.json.gz'
            need(sha256(archive.read_bytes()).hexdigest()==S.DIGESTS[h][1],f'h{h} archive digest')
            for key,proof in S.B.parse_new(archive).items():
                if key not in self.prior:
                    self.prior[key]=proof
                    self.origins[key]=h
                    self.index[key[:3]].append(key)
        for bands in self.index.values():bands.sort(key=lambda k:k[3:])


def satellite(bound,state,q):
    """Assume q is the exact linear Euler prime; contradict forced satellites."""
    need(q%4==1 and q not in dict(state.exact),'invalid exterior assumption')
    allowed=V._sieve(10_000)
    nodes=0
    def visit(st):
        nonlocal nodes
        nodes+=1;need(nodes<=1000,'satellite tree cap')
        a=V._arithmetic(st)
        if a.conflict or a.x*a.d>bound:return
        named=[p for p in allowed if a.d%p==0]
        need(named,'unresolved satellite leaf')
        if V._size(st,a,named)>bound:return
        p=named[0];v,d=V._vp(a.d,p)
        e=v+v%2
        while a.x*d*p**e<=bound:
            visit(V.State(tuple(sorted((*st.exact,(p,e))))))
            e+=2
    visit(V.State(tuple(sorted((*state.exact,(q,1))))))
    return nodes


def replay(height,tool,*,pinned=True):
    need(height==190,'unsupported cell')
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
    exterior=[]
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
        need(ext_count<=100_000,'exterior proof enumeration cap')
        for q in range(ext_first,ext_first+M*ext_count,M):
            if q%(M*p)==deep:
                exterior.append((j,q,0));continue
            base=next((b for b in (2,3,5,7,11,13,17,19,23) if 1<b<q and pow(b,q-1,q)!=1),None)
            if base is None:
                t=(q+1)//2; W=t//gcd(t,U)
                # Here q is exterior to XD; a non-coprime return with exact X
                # contradicts its valuations. The remaining two factors divide
                # N/(XD), and q cannot divide W because W divides (q+1)/2.
                if gcd(W,ar.x)>1 or q*W>H:
                    exterior.append((j,q,-1));continue
                exterior.append((j,q,-1-satellite(bound,st,q)))
            else:
                exterior.append((j,q,base))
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
    counts=tuple(sum(tool.origins[k]==h for k in tool.reused_208) for h in (208,204,198,196,192))
    result=(nonlinear['roots'],windows,old,supp,direct,*counts,len(tool.gaps),probes+tool.total_direct,len(exterior))
    tool.exterior=exterior
    if pinned:
        need(result==PINS[height],'coverage census changed')
        need(sha256(repr(exterior).encode('ascii')).hexdigest()==EXTERIOR_DIGEST,'exterior progressions changed')
        need(sha256(gap_bytes(tool.gaps)).hexdigest()==DIGESTS[height][0],'gap digest changed')
    if not tool.collect:
        need(pinned and tool.used_new==tool.new.keys(),'omitted or extraneous gap witness')
    return dict(zip(('nonlinear_roots','windows','h212','h210','h210_direct','h208','h204','h198','h196','h192','fresh','probes','exterior_raw'),result))


def main():
    sys.set_int_max_str_digits(0)
    need(len(sys.argv) in (1,2,3),'usage: Replay.py [receipt] or --gaps OUTPUT')
    if len(sys.argv)==3:
        need(sys.argv[1]=='--gaps','bad option')
        tool=Neighbors(collect=True)
        print('DIAGNOSTIC ONLY:',replay(190,tool),flush=True)
        Path(sys.argv[2]).write_bytes(gap_bytes(tool.gaps))
    else:
        path=Path(sys.argv[1]) if len(sys.argv)==2 else HERE/'H190.json.gz'
        if len(sys.argv)==1:need(sha256(path.read_bytes()).hexdigest()==DIGESTS[190][1],'bundled receipt digest changed')
        print('PROVED pinned 19x46.q10.f16.h190;',replay(190,Neighbors(cert=path)),flush=True)


if __name__=='__main__':main()
