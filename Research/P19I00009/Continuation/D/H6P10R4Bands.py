"""Finish the 88 wide ordinary T-carrier classes for deepest P10 R4."""
import gzip,json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P10LastAxis import run,ROOT,K,AX
import H6W4Adaptive as A

KEY=ROOT+[2,K,2,AX[2][0],4]


def boxes(z):
    assert __debug__ and z['scope']==KEY
    assert z['closed_interior'] and z['interior_remaining']==z['tested']==0 and z['raw_floor']==2647
    assert z['exterior']==[[0,0],[282,9435],[0,0]]
    a,b,c=z['scan']['sources'];assert a['closed'] and c['closed'] and a['paths']==c['paths']==0
    assert (b['coordinates'],b['paths'],b['tail_filtered'],b['tail_retained'])==(282,9435,141,141)
    w=[]
    for s in b['scans']:
        assert not any(s[x] for x in ('guarded','hit_guard','divisors')) and len(s['wide'])==s['oversize'];w.extend(s['wide'])
    assert len(w)==88 and sum(s['work'] for s in b['scans'])==492722
    return w


def run_bands(z,raw):
    r=A.check(boxes(z),json.loads(gzip.decompress(raw)))
    assert r==dict(boxes=88,verified=176,pending=[],roots=0,closed_role=True)
    z=dict(z);del z['scan'];z.update(polynomials=r,closed=True,closed_exterior=True);return z

if __name__=='__main__':
    raw=(HERE/'H6P10R4Polys.json.gz').read_bytes();assert sha256(raw).hexdigest()=='3f71785d2f0d2c0082c63be9dfafe82bfa9fb82a562fe5a289bce63f554e2bbc'
    z=run_bands(json.loads(json.dumps(run(2,[4],'scan')['results'][0])),raw)
    assert z==json.loads((HERE/'H6P10R4BandsReceipt.json').read_bytes());print(json.dumps(z,sort_keys=True))
