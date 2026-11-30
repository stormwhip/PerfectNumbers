"""Replay specified proof packages with V simultaneous-cost DP in isolated child processes. --jobs n --gmp (optional acceleration), no discovery required by default."""
import sys,json,argparse,time
from pathlib import Path
from multiprocessing import Pool
from functools import cache
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v));from Grafts import Cross,S,A
sys.path.insert(0,str(A));import Replay as RR
@cache
def setup(n):
 RR.A.C.Forest=Cross;return RR.bank(n)
def worker(task):
 n,k,j=task;setup(n);RR.run_job(task);return 1
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('packages',nargs='+');parser.add_argument('--jobs',type=int,default=1);parser.add_argument('--gmp',action='store_true');parser.add_argument('--key');parser.add_argument('--power');args=parser.parse_args();jobs=[]
 for n in args.packages:
  rows=json.loads((A/n).read_bytes())['rows'];jobs.extend((n,k,j) for k,r in rows.items() if not args.key or k==args.key for j in (list(map(int,r['powers'])) if 'powers' in r else [None]) if not args.power or j==int(args.power))
 assert jobs;print('starting V cross-DP',args.packages,len(jobs),flush=True)
 if args.jobs==1:res=list(map(worker,jobs))
 else:
  with Pool(args.jobs) as pool:res=list(pool.imap_unordered(worker,jobs))
 print('V verified',sum(res),'of',len(jobs),flush=True)
