"""Optional independent generator of many finite CHGN packets; never used in proof."""
import argparse,gzip,json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from functools import partial
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Bounded import path,discover

def worker(ij,K,block,dep,mh,cap):
    sys.set_int_max_str_digits(0);i,j=ij;target=path(K,block,i,j)
    if target.exists():return 'existing',0
    sys.path.insert(0,dep)
    estimate,_=discover(K,block,i,j,mh,True,cap)
    if estimate is None:return 'incomplete',0
    rec,ds=discover(K,block,i,j,mh,False,cap)
    if rec is None:return 'incomplete',0
    target.parent.mkdir(exist_ok=True)
    with target.open('xb') as f:f.write(gzip.compress((json.dumps(rec,separators=(',',':'))+'\n').encode('ascii'),mtime=0))
    return 'proved',len(ds)

def main():
    import argparse
    from NetGrid import project,original_block,P,S
    p=argparse.ArgumentParser();p.add_argument('K',type=int);p.add_argument('--flint-dir',required=True,type=Path);p.add_argument('--block',default='C',choices=('A','C'));p.add_argument('--imin',type=int,default=0);p.add_argument('--imax',type=int,default=61);p.add_argument('--windows',type=int,default=10);p.add_argument('--workers',type=int,default=2);p.add_argument('--max-h',type=int,default=16);a=p.parse_args()
    excluded={tuple(t)for t in project(a.K)['large_'+a.block]};dep=str(a.flint_dir.resolve(strict=True));jobs=[]
    from NetGrid import A,C
    from math import log10
    for i in range(a.imin,a.imax+1):
        for j in range(26 if a.block=='C' else 29):
            if not original_block(a.block,i,j) or (i,j) in excluded or path(a.K,a.block,i,j).exists():continue
            # Heuristic job ordering only; omission never confers coverage.
            x=log10(P**i*S**j);z=log10(C if a.block=='C' else A);q=min(z/2,(82.09945-a.K+1.95*x)*8/7);margin=x+log10(412 if a.block=='C' else 1076)-q*(1-q/z)
            jobs.append((-margin,i,j))
    tasks=[(i,j) for _,i,j in sorted(jobs)];print('targets',len(tasks),flush=True)
    with ProcessPoolExecutor(a.workers) as pool:
        for ij,res in zip(tasks,pool.map(partial(worker,K=a.K,block=a.block,dep=dep,mh=a.max_h,cap=a.windows),tasks)):
            print(ij,*res,flush=True)
if __name__=='__main__':sys.set_int_max_str_digits(0);main()
