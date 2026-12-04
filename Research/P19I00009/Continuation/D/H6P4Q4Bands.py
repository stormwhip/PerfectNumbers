"""Cold exact certificates for 22 remaining P⁴/Q⁴ anonymous exterior classes."""
import argparse,gzip,json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6OtherNestLinear import run
from H6OtherNested import P,OWN
import H6W4Adaptive as A


def boxes(z):
    assert __debug__ and z['scope']==[18,6,P,4,OWN[4],4]
    assert z['closed_interior'] and z['interior_remaining']==z['tested']==0 and z['raw_floor']==2623
    assert z['exterior']==[[0,0],[831,67464],[0,0]]
    a,t,b=z['scan']['sources'];assert a['closed'] and b['closed'] and not a['paths'] and not b['paths']
    assert t['coordinates']==831 and t['paths']==67464
    w=[]
    for s in t['scans']:
        assert not any(s[k] for k in ('guarded','hit_guard','divisors')) and len(s['wide'])==s['oversize'];w.extend(s['wide'])
    assert len(w)==22
    return w


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--discover-from',type=Path);a=p.parse_args()
    dst=HERE/'H6P4Q4Polys.json.gz'
    if a.discover_from:
        z=[o for l in a.discover_from.read_bytes().splitlines() if l.startswith(b'{') and (o:=json.loads(l)).get('scope')==[18,6,P,4,OWN[4],4]]
        assert len(z)==1;w=boxes(z[0]);g='Research/P19I00009/Continuation/C/.discovery/tools/usr'
        cmd=['wsl','-e','env',f'LD_LIBRARY_PATH={g}/lib/x86_64-linux-gnu','timeout','220',f'{g}/bin/gp','-fq','-s','128M']
        print(json.dumps(A.discover(w,cmd,dst,batch=100),sort_keys=True));return
    raw=dst.read_bytes();assert sha256(raw).hexdigest()=='6ba7684a94bfd1a7d190d7c2f8ae1fb587ed957b9fd8161e36d90be87016e3fd'
    z=json.loads(json.dumps(run(4,4,True)));w=boxes(z);r=A.check(w,json.loads(gzip.decompress(raw)))
    assert r==dict(boxes=22,verified=46,pending=[],roots=0,closed_role=True)
    print(json.dumps(dict(scope=z['scope'],closed=True,raw_floor=2623,closed_interior=True,closed_exterior=True,tested=0,interior_remaining=0,polynomials=r),sort_keys=True))

if __name__=='__main__':main()
