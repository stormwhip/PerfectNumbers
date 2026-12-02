"""Fill only the independently regenerated gaps for one neighboring height."""
import argparse
import gzip
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
# Legacy discovery imports its own Replay.py. Bind it explicitly, not ours.
sys.path.insert(0,str(HERE.parent/'Neighbor208'))
spec=spec_from_file_location('_neighbor208_discover',HERE.parent/'Neighbor208'/'Discover.py')
D=module_from_spec(spec)
parent=spec_from_file_location('_neighbor208_replay',HERE.parent/'Neighbor208'/'Replay.py')
prior=module_from_spec(parent);parent.loader.exec_module(prior)
sys.modules['Replay']=prior
spec.loader.exec_module(D)


def tile(key,max_h):
    """Split by divisor magnitude when a gap spans several dyadic shells."""
    n,m,r,start,end=key
    windows=[];pending=[(start,end)];tries=[]
    while pending:
        lo,hi=pending.pop()
        if hi-lo<16:
            windows.append([hi,'direct']);continue
        _,X,low,_=D.C.window_parameters(n,m,r,lo,hi)
        proof=None
        for h in range(3,max_h+1):
            variants=[k for k in range(1,h) if D.cubic_upper(n,low,X,h,k)]
            if not variants:continue
            for k in variants:
                proof=D.proof(n,m,r,lo,hi,h,k,tries)
                if proof is not None:break
            break
        if proof is not None:
            D.C.verify_window(n,m,r,lo,hi,proof)
            windows.append([hi,proof]);continue
        a=(m*lo+r).bit_length();b=(m*hi+r).bit_length()
        mid=(lo+hi)//2
        if b-a>=6:
            split=(1<<((a+b)//2))-1
            mid=min(hi-1,max(lo,(split-r)//m))
        pending.extend([(mid+1,hi),(lo,mid)])
        if len(windows)+len(pending)>4096:raise ValueError('tile cap')
    list(prior.check_new(tuple(key),windows))
    return windows,tries


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('height',type=int,choices=(204,198))
    p.add_argument('--max-h',type=int,choices=range(3,65),default=14)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    gs=json.loads((HERE/f'Gaps{a.height}.json').read_bytes())
    rows=[]
    for i,key in enumerate(gs):
        t=perf_counter()
        ws,tries=D.tile(key,a.max_h,4096,0) if a.height==204 else tile(key,a.max_h)
        rows.append([key,ws])
        print(a.height,i,'windows',len(ws),'dim',max((x[0] for x in tries),default=0),
              'matrix bits',max((x[2] for x in tries),default=0),'seconds',round(perf_counter()-t,2),flush=True)
    raw=json.dumps(dict(version=1,gaps=rows),separators=(',',':')).encode('ascii')+b'\n'
    a.output.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))


if __name__=='__main__':main()
