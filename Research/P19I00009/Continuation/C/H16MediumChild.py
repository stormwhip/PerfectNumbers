"""Cold exact h16 child heights 26 and 34 anonymous exterior completions."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H16HighChild import run as base,context
from H18Carrier import scan_carrier
from H14Lattice import bands,roots


def verify(wide,packet):
    assert __debug__
    digest=sha256(json.dumps(wide,separators=(',',':')).encode()).hexdigest()
    assert digest==packet['wide_sha256'] and len(wide)==len(packet['classes'])
    tested=potential=0
    for w,fs in zip(wide,packet['classes']):
        zoo=list(bands(w,ratio=10));Z,M=w[5:7]
        assert len(zoo)==len(fs)
        for (_,g,X,a),f in zip(zoo,fs):
            assert X>0 and len(f)==3 and any(f) and all(type(v) is int for v in f)
            c,b,k=f
            assert (c-b*a+k*a*a)%Z==0 and abs(c)+abs(b)*X+abs(k)*X*X<g
            xs=[x for x in roots(k,b,c) if 0<=x<=X]
            assert all(Z%(g+M*x)!=0 for x in xs)
            potential+=len(xs);tested+=1
    return dict(wide_classes=len(wide),wide_sha256=digest,ratio=10,tested=tested,root_candidates=potential,divisors=0)


def run():
    assert __debug__
    out=[]
    for e,z in zip((26,34),base((26,34))['cuts']):
        assert {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and z['linear']['closed_interior']
        a=scan_carrier(*context(e),details=True)
        assert a['scope']==z['scope'] and a['targets']==z['linear']['targets'] and a['role']=='exterior_unnamed_linear_euler'
        assert [b['source'] for b in a['sources']]==[0,1,2,3] and all(a['sources'][j]['closed'] for j in (0,2,3))
        s=a['sources'][1]['scan']; assert s['index']==19 and not any(s[k] for k in ('guarded','hit_guard','divisors'))
        w=s.pop('wide');d=None
        if e==26:
            assert len(w)==s['oversize']==46
            d=verify(w,json.loads((HERE/'H16MediumPolys.json').read_bytes())); assert d['tested']==4562
        else:
            assert a['closed_exterior'] and not w
        out.append(dict(scope=z['scope'],price=z,scan=a,certificate=d,closed=True))
    return dict(scope=out[0]['scope'][:4],cuts=out,exact_heights_excluded=[26,34])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H16MediumChildReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
