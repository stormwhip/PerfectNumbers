"""Exact whole-fibre cold checker for v_q=6; no whole (19,46) key claim."""
from pathlib import Path
import sys, runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyCubes import *
from subprocess import run
from collections import Counter


def ancestral():
    """Recompute 238 statuses and the 12 historical unconditional additions."""
    ff=load(R/'DualKeyBreakthrough2400/F/Forest238.json')
    rect={(f,g) for f in range(2,29,2) for g in range(2,35,2)}
    assert set(ff)=={f'{f},{g}' for f,g in rect} and len(rect)==238
    old=load(K46/'certs/cert46_q6_closed.json');book=old['ecpp'];vk,edges,pr=O.extras()
    only={tuple(t['cell']):t for t in old['closedCells']}
    assert len(only)==12==len(old['closedCells'])
    @cache
    def prove(n):
        if n<2**64:return pc.prime64(n)
        return ecpp(n,book[str(n)]) if str(n) in book else pr(n)
    stats=Counter();remaining=set();special=set()
    for f,g in sorted(rect):
        rows=[(19,46),(O.q,6),(O.g0,f),(O.D,g)]
        st=C.State(rows); n=f'{f},{g}';tag,d=ff[n]
        if st.conflict or st.base>B or st.S>2*st.X:
            assert (tag,d)==('direct',None) and (f,g) not in only
            stats['direct']+=1;continue
        rr,ed=O.graph(st,vk,edges,1);C.validate_forest(st,rr,ed,32,prove)
        L=C.Forest(st,rr,ed,32).lower()[0]
        assert L==independent(st,rr,ed,32) and d==len(str(L))-1
        expected='closed' if L>B else 'open';assert tag==expected
        if L>B:
            assert (f,g) not in only
            stats['forest']+=1;continue
        if (f,g) not in only:
            remaining.add(f'{f}_{g}');continue
        x=only[f,g];add=[]
        assert x['floorBefore']==len(str(L))-1
        for z in x['newRoots']:
            p=int(z['r']);assert prove(p) and z['vD']==C.valuation(st.D,p)>0
            assert p not in rr and p not in dict(ed) and p not in vk
            add.append(p)
        roots=sorted(set(rr)|set(add));C.validate_forest(st,roots,ed,32,prove)
        L=C.Forest(st,roots,ed,32).lower()[0]
        assert L==independent(st,roots,ed,32) and L>B and x['floorAfter']==len(str(L))-1
        special.add((f,g));stats['published-added']+=1
    assert special==set(only) and stats=={'direct':38,'forest':143,'published-added':12}
    assert remaining=={f'{f}_{g}' for f,g in old['openCellsRemaining']} and len(remaining)==45
    print('PASS historical full q^6 rectangle: 238 = 38 direct + 143 dual forest + 12 added + 45 open',flush=True)
    return remaining


def leaf_records(fname,remain):
    p=json.loads(gzip.decompress((HERE/fname).read_bytes()));_,_,bp=bank();seen=set()
    for k,v in p['cells'].items():
        assert k in remain and k not in seen;seen.add(k)
        ct,floor=verify_one(k,v,bp);print('PASS final q^6 exact cell',k,dict(ct),floor,flush=True)
    assert len(p['remaining'])==len(set(p['remaining'])) and set(p['remaining'])==remain-seen
    return remain-seen


def main():
    if not __debug__:
        raise SystemExit('Assertions must be enabled for proof replay')
    args=[x for x in sys.argv[1:] if not x.startswith('--')]
    fname=args[0] if args else 'Q6Final.json.gz'
    if fname=='Q6Final.json.gz':
        from Pins import verify
        verify()
    # Import wrapper by path so the separately frozen Verify46 module retains its own slot.
    v=runpy.run_path(str(HERE/'Verify.py'));v['base46_primes']()
    for script in ('Verify46.py','VerifyAlternate.py','VerifyDOne.py'):
        cp=run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(R/'FinalNight2400/TenNext'/script)],check=True,text=True,capture_output=True)
        print(cp.stdout.strip(),flush=True)
    assert set(v['raw46']())==(remain:=ancestral())
    bundle=load(HERE/'Certificates.json');growth=load(HERE/'GrowthCertsV2.json');sha='b432094fc9f9811f2a35c4e36bad1884f19ba519'
    assert bundle['baseline']==growth['baseline']==sha
    old=bundle['46'];seen=v['verify_cases'](old['cells'],46,remain)
    remain-=seen;assert remain==set(old['remaining']) and len(remain)==41
    g=growth['46'];seen=v['verify_cases'](g['cells'],46,remain)
    remain-=seen;assert remain==set(g['remaining']) and len(remain)==17
    remaining=leaf_records(fname,remain)
    if remaining:
        if '--allow-open' not in sys.argv:raise AssertionError(('q^6 remains open',sorted(remaining)))
        print('INCOMPLETE q^6:',sorted(remaining),flush=True)
    else:print('PROVED FULL FIRST FIBRE (19,46) v_q=6 ONLY; 238 = 38 + 143 + 12 + 4 + 24 + 17; q^10 and q^12 not closed; zero full keys and shards.',flush=True)

if __name__=='__main__':main()
