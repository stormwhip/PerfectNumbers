"""Recompute independent h sectors in parallel; multiprocessing file-worker support."""
import sys,json,concurrent.futures,pathlib,hashlib,gzip
here=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(here))
def one(args):
    h,path=args;import GenericCheck
    return h,GenericCheck.go(path,h)
if __name__=='__main__':
    path=here/'Packed432.json.gz';
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:ans=list(pool.map(one,[(h,path) for h in range(2,39,2)]))
    leaves=[];stats={}
    for h,(v,s) in ans:
        leaves+=v;print(h,len(v),s,flush=True)
        for k,val in s.items():stats[k]=stats.get(k,0)+val
    (here/'fixed-expected.tmp').write_text(json.dumps(leaves,separators=(',',':'))+'\n');print(len(leaves),stats,flush=True)
