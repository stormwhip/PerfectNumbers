"""Partition the sole fourth-child carrier by exact receiving coordinates."""
from argparse import ArgumentParser
from math import gcd,prod
from pathlib import Path
from subprocess import run as child
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D,H18Linear as L
from Scope import B


def scan(k,r,kn,ts,s,*,probe=False):
    ts=(*ts,D.Q[16]);X,F,raw,J,ts,g,bs=L.bank(r,kn,ts,s['absent_bases'],s.get('height_lower_bounds',()))
    U,paths=L.windows(X,F,raw,J,ts,g,bs);assert len(paths)==3 and not paths[0] and not paths[2]
    d,Z,_=bs[0];assert d==19 and gcd(Z,2*d*prod(ts))==1 and min(ts)>(B//X).bit_length()+1
    allkeys=sorted(paths[1]);assert len(allkeys)==700
    items=[]
    for v in allkeys:
        p=paths[1][v];assert min(a for _,a,_ in p)>(B//X).bit_length()+1
        items.append([v,p])
    cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/'H2Desc16CarrierWorker.py')]
    z=child(cmd,check=True,text=True,input=json.dumps([ts,d,Z,U[1],items]),stdout=-1)
    rs=json.loads(z.stdout);assert [tuple(t['coordinates']) for t in rs]==allkeys
    for t in rs:
        v=t['coordinates'];t=t['scan']
        if probe and not t['closed']:print(v,{f:t[f] for f in ('work','guarded','hit_guard','oversize','divisors')},file=sys.stderr,flush=True)
    return dict(scope=k,targets=ts,role='exterior_unnamed_linear_euler',sources=[0,1,2],coordinate_count=len(rs),rows=rs,closed=all(x['scan']['closed'] for x in rs))


def run(*,probe=False):
    assert __debug__
    return D.run(16,heights=(4,),inspect=lambda *a:scan(*a,probe=probe))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--probe',action='store_true');a=ap.parse_args();print(json.dumps(run(probe=a.probe),indent=2))
