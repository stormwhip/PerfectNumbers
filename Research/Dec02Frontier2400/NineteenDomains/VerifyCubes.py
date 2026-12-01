"""Cold exact replay of complete support truth cubes in the q^6 rectangle."""
from pathlib import Path
import sys, runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
_v=runpy.run_path(str(Path(__file__).resolve().with_name('Verify.py')))
from FrozenCore import *
from fractions import Fraction as F
from functools import cache
from math import gcd, prod
from collections import Counter
from StrengthCore import abundance, first


def independent(s, roots, owners, head):
    """Independent transfer of frozen PivotCheck with explicit support."""
    D=s.S//gcd(s.S,s.X);assert gcd(D,s.X)==1
    hs={z:max(1,C.valuation(D,z)) for z in roots}
    base=s.X*D//prod(z**C.valuation(D,z) for z in roots)
    pool=s.X*D*prod(z for z,t in owners)*prod(s.present-s.rows.keys())
    bad=prod(s.bad)
    kids={z:[] for z in set(roots)|{z for z,t in owners}}
    for z,t in owners:kids[t].append(z)
    @cache
    def node(z,g):
        plain=opt=B+1
        for odd in (False,True):
            if odd and (s.fixed_euler or z%4!=1 or gcd(z+1,bad)!=1):continue
            f=g+((1-g)%4 if odd else g%2); count=0
            while count<head and z**f<(opt if odd else plain):
                yz=z**f;S=(z*yz-1)//(z-1)
                if gcd(S,bad)==1:
                    count+=1;assert S%(1+odd)==0;S//=1+odd
                    T=S
                    while (b:=gcd(T,pool))>1:T//=b
                    w=yz*T;acts=[]
                    for y in kids[z]:
                        d=C.valuation(S,y)
                        if d:acts.append(node(y,d))
                    w*=prod(a for a,b in acts)
                    if not odd:
                        plain=min(plain,w);w=min([w]+[w//a*b for a,b in acts])
                    opt=min(opt,w)
                f+=4 if odd else 2
            opt=min(opt,z**f)
            if not odd:plain=min(plain,z**f)
        return plain,opt
    pair=[node(z,g) for z,g in hs.items()]
    val=base*prod(a for a,b in pair)
    ans=min([val]+[val//a*b for a,b in pair]);node.cache_clear();return ans


def verify_one(tag, rec, bp):
    f,g=map(int,tag.split('_'));rows=[(19,46),(O.q,6),(O.g0,f),(O.D,g)]
    assert rows==list(map(tuple,rec['rows']))
    raw=C.State(rows);assert not raw.conflict
    ps=rec['support'];assert ps==[p for p in (3,5,7,11,13) if raw.D%p and p not in raw.rows]
    cnt=Counter();marks=set();minimum=None
    for k,p in rec['branches']:
        assert 0<=k<1<<len(ps) and k not in marks;marks.add(k)
        pres=[u for i,u in enumerate(ps) if k>>i&1];ban=[u for u in ps if u not in pres]
        s=C.State(rows,present=pres,absent=ban);kind=p['method'];cnt[kind]+=1
        if kind=='conflict':assert s.conflict;continue
        assert not s.conflict
        if kind=='split':
            from SplitReplay import verify_split
            cert, open_part = verify_split(rows,ps,k,p['record'],bp,independent)
            assert cert and not open_part
            continue
        rr=p['roots'];assert len(set(rr))==len(rr) and set(pres)<=set(rr)
        @cache
        def prime(n):
            assert type(n)==int and n>2
            if str(n) in p['ecpp']:return ecpp(n,p['ecpp'][str(n)])
            if n<2**64:return pc.prime64(n)
            return bp(n)
        assert all(prime(z) and z not in s.rows and z not in s.bad and (s.D%z==0 or z in pres) for z in rr)
        if kind=='abundance':
            hs={z:max(1,C.valuation(s.D,z)) for z in rr}
            ab={z:abundance(z,first(z,h,False,s.bad)) for z,h in hs.items()}
            ds=[F(1)]
            if not s.fixed_euler:
                ds.extend(abundance(z,t)/ab[z] for z,h in hs.items() if (t:=first(z,h,True,s.bad)))
            n=prod(abundance(z,e) for z,e in rows)*prod(ab.values())*min(ds)
            assert n>2 and n==F(p['lower'])
        elif kind=='forest':
            ee=p['owners'];h=p['head'];C.validate_forest(s,rr,ee,h,prime)
            n=C.Forest(s,rr,ee,h).lower()[0];m=independent(s,rr,ee,h)
            assert n==m==int(p['lower']) and n>B,(tag,k,len(str(n)),len(str(m)))
            minimum=n if minimum is None else min(minimum,n)
        elif kind=='strong':
            from CubeStrength import strengthened
            ee=p['owners'];h=p['head'];C.validate_forest(s,rr,ee,h,prime)
            n,r,_=strengthened(s,rr,ee,h,p['trial'])
            m=independent(s,rr,ee,h);assert m<=r or r==0
            assert n==int(p['lower']) and n>B,(tag,k,len(str(n)))
            minimum=n if minimum is None else min(minimum,n)
        elif kind=='rough':
            from CubeRough import supplement
            ee=p['owners'];h=p['head'];C.validate_forest(s,rr,ee,h,prime)
            scanner=sys.argv[sys.argv.index('--scanner')+1] if '--scanner' in sys.argv else None
            n,r,_=supplement(s,rr,ee,h,p['rough'],scanner)
            assert r>=independent(s,rr,ee,h)
            assert n==int(p['lower']) and n>B,(tag,k,len(str(n)))
            minimum=n if minimum is None else min(minimum,n)
        else:raise AssertionError((tag,k,kind))
    assert marks==set(range(1<<len(ps)))
    return cnt,len(str(minimum))-1 if minimum else None


def main():
    assert __debug__
    fname=sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else 'CubeCerts.json'
    src=HERE/fname
    f=json.loads(gzip.decompress(src.read_bytes())) if src.suffix=='.gz' else load(src)
    prev=load(HERE/'GrowthCertsV2.json')['46']
    _v['base46_primes']();raw=_v['raw46']()
    assert set(prev['remaining'])<=raw
    _,_,bp=bank();seen=set()
    for k,v in f['cells'].items():
        assert k in prev['remaining'] and k not in seen;seen.add(k); cnt,lo=verify_one(k,v,bp)
        print('PASS q^6 cube',k,'branches',dict(cnt),'smallest forest floor',lo,flush=True)
    assert set(f['remaining'])==set(prev['remaining'])-seen and len(f['remaining'])==len(set(f['remaining']))
    print('PASS q^6 truth cube partition:',len(prev['remaining']),'=',len(seen),'new +',len(f['remaining']),'remaining',flush=True)

if __name__=='__main__':main()
