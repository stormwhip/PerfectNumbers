"""Exact four exterior carrier bands for the terminal P12 K square."""
import argparse,gzip,json,sys
from pathlib import Path
from hashlib import sha256
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P12Square import run,KEY,K
import H6W4Adaptive as A


def boxes(z):
    assert __debug__ and z['scope']==KEY+[K,2]
    assert z['closed_interior'] and z['interior_remaining']==z['tested']==0 and z['raw_floor']==2652
    assert z['exterior']==[[0,0],[126,1839],[0,0]]
    a,b,c=z['scan']['sources'];assert a['closed'] and c['closed'] and a['paths']==c['paths']==0
    assert (b['coordinates'],b['paths'],b['tail_filtered'],b['tail_retained'])==(126,1839,63,63)
    wide=[]
    for s in b['scans']:
        assert not any(s[x] for x in ('guarded','hit_guard','divisors')) and len(s['wide'])==s['oversize'];wide.extend(s['wide'])
    assert len(wide)==4 and sum(s['work'] for s in b['scans'])==95990
    return wide


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--discover-from',type=Path);a=p.parse_args();dst=HERE/'H6P12K2Polys.json.gz'
    if a.discover_from:
        wide=boxes(json.loads(a.discover_from.read_bytes())['results'][0]);g='Research/P19I00009/Continuation/C/.discovery/tools/usr'
        command=['wsl','-e','env',f'LD_LIBRARY_PATH={g}/lib/x86_64-linux-gnu','timeout','220',f'{g}/bin/gp','-fq','-s','128M']
        print(json.dumps(A.discover(wide,command,dst,batch=100),sort_keys=True));return
    raw=dst.read_bytes();assert sha256(raw).hexdigest()=='e4da3ab1ad867985139a75e041d01e4b398a025a043e1a701b3d31405bc436f0'
    z=json.loads(json.dumps(run([2],'scan')['results'][0]));r=A.check(boxes(z),json.loads(gzip.decompress(raw)))
    assert r==dict(boxes=4,verified=8,pending=[],roots=0,closed_role=True)
    del z['scan'];z.update(polynomials=r,closed=True,closed_exterior=True)
    assert z==json.loads((HERE/'H6P12K2Receipt.json').read_bytes());print(json.dumps(z,sort_keys=True))

if __name__=='__main__':main()
