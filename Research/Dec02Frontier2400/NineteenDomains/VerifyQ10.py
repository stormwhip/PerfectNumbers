"""Exact cold replay of unconditional q^10 joint-cell exclusions."""
from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from FrozenCore import *
from VerifyCubes import independent
from Q10Projection import full10
from CubeStrength import strengthened
from collections import Counter
from subprocess import run


def main():
    if not __debug__: raise SystemExit("Assertions must be enabled")
    f=HERE/(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else 'Q10Cells.json.gz')
    pack=json.loads(gzip.decompress(f.read_bytes()));raw,cts=full10()
    assert pack['baseline']=='b432094fc9f9811f2a35c4e36bad1884f19ba519'
    assert dict(cts)=={('live','live'):1935,('inner','inner'):2,('size','size'):1897}
    runpy.run_path(str(HERE/'Verify.py'))['base46_primes']()
    if '--prechecked-projection' not in sys.argv:
        src=R/'FinalNight2400/TenNext/Verify46.py'
        out=run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(src)],check=True,text=True,capture_output=True).stdout
        assert 'PASS: 13 exact children' in out
    else:
        print('LOCAL PASS ONLY: inherited all-alpha high A10 projection not replayed by this command',flush=True)
    _,_,bp=bank();out=Counter();edgebook=pack.get('edgebook')
    if edgebook is not None:assert len({tuple(e) for e in edgebook})==len(edgebook)
    for name,c in pack['cells'].items():
        rows,typ=raw[name]; assert typ=='live' and rows==list(map(tuple,c['rows']))
        rr=c['roots'];ee=c['owners'];head=c['head'];s=C.State(rows);assert not s.conflict and not s.fixed_euler
        if edgebook is not None:
            assert ee==sorted(set(ee)) and all(0<=i<len(edgebook) for i in ee)
            ee=sorted(edgebook[i] for i in ee)
        @cache
        def prime(n):
            if n<2**64:return pc.prime64(n)
            return ecpp(n,c['ecpp'][str(n)]) if str(n) in c['ecpp'] else bp(n)
        C.validate_forest(s,rr,ee,head,prime)
        x=C.Forest(s,rr,ee,head).lower()[0];assert x==independent(s,rr,ee,head)
        if c['method']=='forest':L=x
        else:
            assert c['method']=='strong';L,y,a=strengthened(s,rr,ee,head,c['trial']);assert y>=x or y==0
        assert L==int(c['lower']) and L>B
        out[int(name.split('_')[0])]+=1
        print('PASS',name,c['method'],len(str(L))-1,flush=True)
    extra=pack.get('cubes',{});assert not(set(extra)&set(pack['cells']))
    for name,c in extra.items():
        rows,typ=raw[name];assert typ=='live' and rows==list(map(tuple,c['rows']))
        s=C.State(rows);ps=c['support'];assert ps==[p for p in (3,5,7,11,13) if s.D%p and p not in s.rows]
        marks=set()
        for i,r in c['branches']:
            assert 0<=i<2**len(ps) and i not in marks;marks.add(i)
            present=[p for j,p in enumerate(ps) if i>>j&1];s=C.State(rows,present=present,absent=sorted(set(ps)-set(present)))
            if r['method']=='conflict':assert s.conflict;continue
            rr=r['roots'];ee=r['owners'];h=r['head'];assert not s.conflict and set(present)<=set(rr)
            if edgebook is not None:
                assert ee==sorted(set(ee)) and all(0<=k<len(edgebook) for k in ee)
                ee=sorted(edgebook[k] for k in ee)
            @cache
            def pp(n):
                if n<2**64:return pc.prime64(n)
                return ecpp(n,r['ecpp'][str(n)]) if str(n) in r['ecpp'] else bp(n)
            C.validate_forest(s,rr,ee,h,pp);x=C.Forest(s,rr,ee,h).lower()[0];assert x==independent(s,rr,ee,h)
            assert r['method']=='strong';N,y,z=strengthened(s,rr,ee,h,r['trial']);assert y>=x or y==0
            assert N==int(r['lower']) and N>B
        assert marks==set(range(2**len(ps)))
        print('PASS',name,'complete support cube',len(marks),flush=True);out[int(name.split('_')[0])]+=1
    expected=set(raw)-set(pack['cells'])-set(extra);assert expected==set(pack['remaining']) and len(expected)==len(pack['remaining'])
    print('PASS q^10 unconditional exact all-alpha residue: 1534 =',len(pack['cells'])+len(extra),'new +',len(expected),'remaining',flush=True)
    closed=sorted({int(k.split('_')[0]) for k in raw}-{int(k.split('_')[0]) for k in expected})
    print('Entire second-coordinate rows newly excluded (not a first fibre):',closed,flush=True)
    print('new by v_A10',dict(sorted(out.items())),flush=True)
    print('This is not the prior alpha>=5 price table. Do not add disjoint-axis counts.',flush=True)

if __name__=='__main__':main()
