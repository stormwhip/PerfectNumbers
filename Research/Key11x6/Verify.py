"""Offline bounded dual replay for new exact (11,6) exclusions. No search imports."""
import argparse, hashlib, json, sys, time
from datetime import datetime
from fractions import Fraction
from math import gcd, prod
from pathlib import Path

H=Path(__file__).resolve().parent
C=V=R=PrimeCheck=None

def bind(repo):
    global C,V,R,PrimeCheck
    R=repo.resolve()/'Research'
    for p in (R/'Nov25/Compose',R/'GeminiMorning2400/Key11x6',R/'NightSevenForest/Release'):
        assert p.is_dir(),p
        sys.path.insert(0,str(p))
    import Compose as C
    import Verify11x6 as V
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('FrozenProjectivePrimeCheck',R/'NightSevenForest/Release/PrimeCheck.py')
    PrimeCheck=module_from_spec(spec)
    spec.loader.exec_module(PrimeCheck)

sys.set_int_max_str_digits(0)
DEAD=float('inf')
B=10**2400

def tick():
    if time.time()>=DEAD: raise TimeoutError('verification deadline reached')

def enable_gmp():
    # Optional integer-only acceleration; default replay uses just Python stdlib.
    from gmpy2 import gcd as fast_gcd, mpz
    def fast_strip(x, q):
        x=mpz(x)
        while (d:=fast_gcd(x,q))!=1: x//=d
        return int(x)
    C.gcd=V.gcd=fast_gcd
    C.nonsupport=V.nonsupport=fast_strip

def floor(n): return len(str(n))-1

def sig(q,k): return sum(q**i for i in range(k+1))

def valuations(x,q):
    e=0
    while not x%q:
        x//=q; e+=1
    return e

def strip(x,q):
    while (d:=gcd(x,q))!=1: x//=d
    return x

def state(rows,pr,ab):
    assert rows[0]==(11,6) and len({q for q,k in rows})==len(rows)
    assert len(pr)==len(set(pr)) and len(ab)==len(set(ab))
    assert all(k>=1 for q,k in rows)
    fixed=tuple(q for q,k in rows if k%2)
    ps=prod(q for q,k in rows)
    X=prod(q**k for q,k in rows)
    A=prod(s//(s&-s) for q,k in rows if (s:=sig(q,k)))
    D=strip(A,ps)
    ban=(19,7)+ab
    contradiction=(len(fixed)>1 or any(q%4!=1 or k%4!=1 for q,k in rows if k%2)
                   or gcd(A*ps*prod(pr),prod(ban))!=1 or any(A%(q**(k+1))==0 for q,k in rows))
    return X,A,D,bool(contradiction)

def certify_ban5(rows,pr,ab):
    assert 5 not in ab
    X,A,D,con=state(rows,pr,ab)
    assert not con
    assert A%43==0 or 43 in pr or any(q==43 for q,k in rows)
    assert A%3==0 or 3 in pr or any(q==3 for q,k in rows)
    def I(p,e): return Fraction(sig(p,e),p**e)
    assert I(3,2)*I(5,1)*I(13,1)*I(11,2)>2
    assert sig(3,2)==13 and I(3,4)*I(5,1)*I(11,2)*I(43,2)>2

def independent_dom(rows,r,pr,ab):
    X,A,D,con=state(rows,pr,ab)
    assert not con and (r in pr or D%r==0)
    v=valuations(D,r)
    coeff=X*D//r**v
    k=max(1,v)
    out=[]
    while coeff*r**k<=B:
        tick()
        xx,aa,dd,conflict=state(rows+[(r,k)],pr,ab)
        if not conflict and xx*dd<=B: out.append(k)
        k+=1
    assert coeff*r**k>B
    # Cross-check against the frozen modular/valuation domain code for r|D.
    if v:
        assert V.child_domain(rows,r,absent=ab,present=pr)==(out,k)
    return out,k

class Verify:
    def __init__(self,extra,ecpp):
        self.prim=V.load_banks()
        self.prim.ecpp.update({int(q):rows for q,rows in ecpp.items()})
        for q,rows in ecpp.items():
            tick()
            n=int(q); p=n
            for row in rows:
                assert row[0]==p
                p=PrimeCheck.level(*row)
            assert PrimeCheck.prime64(p) and self.prim.prime(n)
        self.prim.pock.update({int(q):rec for q,rec in extra.items()})
        for q,rec in extra.items():
            fs=[(int(p),int(e)) for p,e in rec['factors']]; n=int(q)
            assert len({p for p,e in fs})==len(fs) and all(1<p<n and e>0 for p,e in fs)
            F=prod(p**e for p,e in fs)
            assert (n-1)%F==0 and F*F>n
            for p,e in fs:
                a=int(rec['witness'][str(p)])
                assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1

    def forest(self,rows,pr,ab,cert,pivot=None):
        tick()
        st=C.State(rows,present=pr,absent=ab)
        v=V.State(rows,present=pr,absent=ab)
        X,A,D,conflict=state(rows,pr,ab)
        assert not conflict and not st.conflict and not v.conflict
        assert st.X==v.X==X and st.S==v.S==A and st.D==v.D==D
        rr=list(map(int,cert['roots'])); edges=[tuple(map(int,x)) for x in cert['owners']]
        hd=cert['head']
        assert all(self.prim.prime(q) for q,k in rows) and all(self.prim.prime(q) for q in pr+ab)
        def checked(q):
            tick()
            assert self.prim.prime(q), ('unproved prime',q)
            return True
        C.validate_forest(st,rr,edges,hd,checked)
        assert V.validate_shape(v,rr,edges,hd)
        d={}; ff=C.Forest(st,rr,edges,hd)
        val=ff.lower()[0]; tick()
        val2=V.forest_lower_indep(v,rr,dict(edges),hd,record=d); tick()
        assert val==val2 and floor(val)==cert['floor']
        if pivot is None: return val
        assert pivot in rr and (D%pivot==0 or pivot in pr)
        assert set(ff.c)==set(d['c']) and ff.c==d['c'] and ff.U==d['U'] and ff.base==d['base']
        p0=[(q,c,ff.node(q,c,0)) for q,c in ff.c.items() if q!=pivot]
        p1=[(q,c,d['nodes'][q,c,0]) for q,c in d['c'].items() if q!=pivot]
        assert p0==p1
        L0=ff.base*prod(x for q,c,x in p0)
        d0=[L0]; d1=[L0]
        if not st.fixed_euler:
            d0 += [L0//x*ff.node(q,c,1) for q,c,x in p0]
            d1 += [L0//x*d['nodes'][q,c,1] for q,c,x in p1]
        assert d0==d1
        return L0,min(d0),ff.U

    def verify(self,rows,pr,ab,cert,allow_partial=False):
        tick()
        meth=cert['method']
        if meth=='forest':
            v=self.forest(rows,pr,ab,cert)
            assert v>B
            return {'floor':floor(v)}
        if meth=='conflict':
            assert state(rows,pr,ab)[3]
            return {'conflict':True}
        if meth in ('ban5','ban5_conflict'):
            certify_ban5(rows,pr,ab)
            if meth=='ban5': return self.verify(rows,pr,(*ab,5),cert['child'])
            assert state(rows,pr,(*ab,5))[3]
            return {'abundancy_contradiction':True}
        if meth=='split35':
            assert 3 not in pr+ab and 5 not in ab
            no3=self.verify(rows,pr,(*ab,3),cert['no3'])
            certify_ban5(rows,(*pr,3),ab)
            has3=self.verify(rows,(*pr,3),(*ab,5),cert['has3'])
            return {'no3':no3,'has3_no5':has3}
        assert meth=='split'
        r=int(cert['pivot']); assert self.prim.prime(r)
        dom,tail=independent_dom(rows,r,pr,ab)
        assert cert['domain']==dom and cert['tail']==tail
        L0,L1,U=self.forest(rows,pr,ab,cert['aux'],r)
        wins=cert['aux_closed']; children={int(k):v for k,v in cert['child'].items()}
        assert len(children)==len(cert['child']) and len(set(wins))==len(wins)
        assert set(wins)|set(children)<=set(dom) and not set(wins)&set(children)
        left=sorted(set(dom)-set(wins)-set(children))
        assert allow_partial or not left
        floors=[]
        for k in wins:
            rr=sig(r,k); rr//=rr&-rr
            lb=(L0 if k%2 else L1)*r**k*strip(rr,U)
            assert lb>B
            floors.append(floor(lb))
        return {'split':r,'domain':dom,'size_tail':tail,'aux_closed':len(wins),'aux_floor_min':min(floors,default=None),
                'children':{k:self.verify(rows+[(r,k)],pr,ab,c) for k,c in sorted(children.items())},'open':left}

def main():
    global DEAD
    if not __debug__:
        raise SystemExit('verification requires assertions; remove -O and -OO')
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('cert',nargs='*',type=Path)
    a.add_argument('--repo',type=Path,default=H.parents[1])
    a.add_argument('--seconds',type=int,default=1200)
    a.add_argument('--deadline',type=datetime.fromisoformat)
    a.add_argument('--partial',action='store_true')
    a.add_argument('--gmp',action='store_true')
    a.add_argument('--ablate32',action='store_true')
    a.add_argument('--output',type=Path)
    a=a.parse_args()
    DEAD=time.time()+a.seconds
    if a.deadline is not None:
        assert a.deadline.tzinfo is not None
        DEAD=min(DEAD,a.deadline.timestamp())
    bind(a.repo)
    if a.gmp: enable_gmp()
    if not a.cert: a.cert=sorted(p for p in H.glob('Fiber*.json') if p.stem[5:].isdigit())
    assert a.cert,'missing certificate(s)'
    results=[]
    t=time.monotonic()
    s=json.loads((R/'GeminiMorning2400/Key11x6/Summary11x6.json').read_bytes())
    f0=json.loads((R/'FlashOvernight2400/Keys11/Residual.json').read_bytes())['keys']['11:6']
    fs=independent_dom([(11,6)],45319,(),())
    assert len(fs[0])==98 and fs[1]==514
    assert sorted(f0['accepted']+f0['residual'])==fs[0]
    cert_dir=R/'GeminiMorning2400/Key11x6/Certs'
    newer={int(f) for fn in ('SingleFibers11x6','SplitFibers11x6') for f in json.loads((cert_dir/(fn+'.json')).read_bytes())}
    remaining=set(fs[0])-set(f0['accepted'])-newer
    assert len(f0['accepted'])==21 and len(newer)==36 and not set(f0['accepted'])&newer
    assert len(remaining)==41 and remaining==set(s['remaining_fibers'])
    # The application revision adds narrower f=196 conditions, not complete fibers.
    for p in a.cert:
        assert p.resolve().parent==H
        raw=p.read_bytes(); d=json.loads(raw)
        rows=[tuple(x) for x in d['rows']]
        assert len(rows)==2 and rows[0]==(11,6) and rows[1][0]==45319 and rows[1][1] in remaining
        v=Verify(d.get('pocklington',{}),d.get('ecpp',{}))
        assert all(v.prim.prime(q) for q in (3,5,7,11,13,19,43,45319)) and sig(11,6)==43*45319
        pr=tuple(d.get('pr',())); ab=tuple(d.get('ab',())); assert (pr,ab) in (((),()),((),(3,)),((),(5,)),((3,),(5,)))
        if ab==(5,): certify_ban5(rows,pr,())
        # A hypothesis branch is never counted as a whole fiber, even if every child is closed.
        proof=v.verify(rows,pr,ab,d['proof'],allow_partial=a.partial)
        result={'f':rows[1][1],'status':'PARTIAL_DOMAIN' if proof.get('open') else ('HYPOTHESIS_BRANCH' if pr or ab else 'VERIFIED_CONDITIONAL'),
                'present':pr,'absent':ab,'cert':p.name,'sha256':hashlib.sha256(raw).hexdigest(),'replay':proof}
        if a.ablate32 and rows[1][1]==32 and not pr and not ab:
            full_cert=d['proof']; assert full_cert['method']=='forest'
            r=max(full_cert['roots']); assert r in {int(x) for x in d['ecpp']}
            assert all(z!=r for _,z in full_cert['owners'])  # the root is a leaf
            bare=dict(full_cert,roots=[z for z in full_cert['roots'] if z!=r],floor=2206)
            assert state(rows,(),())[2]%r==0
            assert v.forest(rows,(),(),bare)<=B
            result['ablation']={'removed_root':r,'same_owner_edges':len(bare['owners']),'floor_without':2206,'floor_with':proof['floor']}
        print(p.name,result['status'],proof.get('open',[]),flush=True)
        results.append(result)
    full=sorted({r['f'] for r in results if r['status']=='VERIFIED_CONDITIONAL'})
    if a.output:
        assert a.output.resolve().parent==H
        assert a.output.resolve() not in {p.resolve() for p in a.cert}
        a.output.write_text(json.dumps({'key':[11,6],'first_domain':98,'frozen_fibers_closed':57,'new_complete_fibers':full,'updated_residual_count':41-len(full),'updated_residual':sorted(remaining-set(full)),'full_key':False,'closed_shards':0,'seconds':round(time.monotonic()-t,3),'records':results},indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
