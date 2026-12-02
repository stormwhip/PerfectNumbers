"""Replay the disjoint f=18 delta and independently enumerate its entire exact row."""
from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from FrozenCore import *
from VerifyCubes import independent
from CubeStrength import strengthened
from Q10Projection import full10
from hashlib import sha256
from collections import Counter

PIN='ca2b4a32496615cccd486dd646e56e5b60c8cebc65f30d90452768ec4327ee55'
BASE='b432094fc9f9811f2a35c4e36bad1884f19ba519'


def main():
    if not __debug__: raise SystemExit("Assertions must be enabled")
    a=(HERE/'Q10Cells.json.gz').read_bytes();assert sha256(a).hexdigest()==PIN
    a=json.loads(gzip.decompress(a));b=json.loads(gzip.decompress((HERE/'Q10Eighteen.json.gz').read_bytes()))
    assert a['baseline']==b['baseline']==BASE and b['predecessor_sha256']==PIN and b['row']==18
    raw,_=full10();row={f'18_{h}' for h in range(2,227,2)};assert row=={k for k in raw if k.startswith('18_')}
    old=set(a['cells'])|set(a['cubes']);remainder=set(a['remaining']);assert len(remainder)==1153 and remainder==set(raw)-old
    domain=row-old;assert domain==remainder&row==set(b['domain']) and len(b['domain'])==88
    plain=b['cells'];cubes=b['cubes'];assert set(plain).isdisjoint(cubes) and set(plain)|set(cubes)==domain and not b['remaining']
    assert set(cubes)=={'18_2'}
    runpy.run_path(str(HERE/'Verify.py'))['base46_primes']()
    _,_,pcf=bank();edges=b['edgebook'];assert len({tuple(e) for e in edges})==len(edges)
    stats=Counter()
    def check(p,st):
        assert not st.conflict
        rr=p['roots'];ee=p['owners'];head=p['head'];assert set(st.present-st.rows.keys())<=set(rr)
        assert ee==sorted(set(ee)) and all(type(k)==int and 0<=k<len(edges) for k in ee)
        ed=sorted(edges[k] for k in ee)
        @cache
        def prime(z):
            if z<2**64:return pc.prime64(z)
            return ecpp(z,p['ecpp'][str(z)]) if str(z) in p['ecpp'] else pcf(z)
        C.validate_forest(st,rr,ed,head,prime)
        n=C.Forest(st,rr,ed,head).lower()[0];assert n==independent(st,rr,ed,head)
        kind=p['method']
        if kind=='strong':
            n,j,l=strengthened(st,rr,ed,head,p['trial']);assert j==0 or j>=C.Forest(st,rr,ed,head).lower()[0]
        else:assert kind=='forest'
        assert n==int(p['lower']) and n>B
        return len(str(n))-1,kind
    for k,p in plain.items():
        rows,status=raw[k];assert status=='live' and rows==list(map(tuple,p['rows']))
        d,m=check(p,C.State(rows));stats[m]+=1;print('PASS f18 new exact cell',k,m,d,flush=True)
    for k,c in cubes.items():
        rows,t=raw[k];assert t=='live' and rows==list(map(tuple,c['rows']));st=C.State(rows);ps=c['support'];assert ps==[p for p in (3,5,7,11,13) if st.D%p and p not in st.rows]
        seen=set()
        for i,p in c['branches']:
            assert i not in seen and 0<=i<2**len(ps);seen.add(i);present=[z for h,z in enumerate(ps) if i>>h&1];st=C.State(rows,present=present,absent=sorted(set(ps)-set(present)))
            if p['method']=='conflict':assert st.conflict;continue
            d,m=check(p,st);print('PASS f18 18_2 mask',i,m,d,flush=True)
        assert seen==set(range(2**len(ps))) and len(seen)==16;stats['cube']+=1
    print('PASS disjoint f18 delta: 113 = 25 pinned predecessor + 88 newly replayed + 0 open.',dict(stats),flush=True)
    print('With independently replayed predecessor, 1534 = 469 excluded + 1065 open; closed second-coordinate rows [14,18,20], q^10 itself open.',flush=True)

if __name__=='__main__':main()
