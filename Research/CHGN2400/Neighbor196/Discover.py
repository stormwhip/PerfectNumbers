"""Discover independently checkable centered certificates using divisor-height tiling."""
import argparse,gzip,json,sys
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
from time import perf_counter

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('_neighbor204_discover',HERE.parent/'Neighbor204'/'Discover.py')
D=module_from_spec(spec);spec.loader.exec_module(D)


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('height',type=int,choices=(196,192))
    p.add_argument('--max-h',type=int,choices=range(3,65),default=16)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    rows=[]
    for i,key in enumerate(json.loads((HERE/f'Gaps{a.height}.json').read_bytes())):
        t=perf_counter();windows,tries=D.tile(key,a.max_h)
        rows.append([key,windows])
        print(i,'windows',len(windows),'dim',max((x[0] for x in tries),default=0),
              'matrix bits',max((x[2] for x in tries),default=0),'seconds',round(perf_counter()-t,2),flush=True)
    raw=json.dumps(dict(version=1,gaps=rows),separators=(',',':')).encode('ascii')+b'\n'
    a.output.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))


if __name__=='__main__':main()
