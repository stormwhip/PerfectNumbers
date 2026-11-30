"""Stable named-package replay: --key f,k,j, --power h or --part i/n; default jobs=1. Lists hashes, key order, and absolute UTC freeze receipt when asked."""
import argparse,hashlib,json,sys,time
from pathlib import Path
from functools import cache
sys.path.insert(0,str(Path(__file__).parent));from Fourth import *

def run_job(work):
 name,key,j=work;d,ck=bank(name);rec=d['rows'][key];family=Path(name).name
 if family.startswith('Graft'):
  ps=set(d['primes']);print('GRAFT',key,check(key,rec,None,ps),flush=True)
 elif family.startswith('Split'):print('SPLIT',key,check_split(key,rec,ck),flush=True)
 elif family.startswith('Nested'):print('NESTED',key,check_deep(key,rec,ck),flush=True)
 elif family.startswith('Four'):checkfour(name,key,j)
 else:raise ValueError(name)

def main():
 a=argparse.ArgumentParser(__doc__);a.add_argument('pack');a.add_argument('--key');a.add_argument('--power',type=int);a.add_argument('--part',default='0/1',help='zero-based i/n over sorted triple/power tasks');a.add_argument('--jobs',type=int,default=1);a.add_argument('--list',action='store_true');args=a.parse_args();f=H/args.pack;pack=json.loads(f.read_bytes());ix,n=map(int,args.part.split('/'));assert 0<=ix<n and 1<=args.jobs<=64;rows=pack['rows'];assert args.key is None or args.key in rows;keys=sorted(rows,key=lambda k:tuple(map(int,k.split(','))));jobs=[]
 for k in keys:
  if args.key and k!=args.key:continue
  if f.name.startswith('Four'):
   js=sorted(map(int,rows[k]['powers']));assert args.power is None or args.power in js;jobs.extend((args.pack,k,j) for j in js if args.power is None or j==args.power)
  else:assert args.power is None;jobs.append((args.pack,k,None))
 jobs=jobs[ix::n];print(f.name,hashlib.sha256(f.read_bytes()).hexdigest(),'part',args.part,'tasks',len(jobs),flush=True)
 if args.list:print(json.dumps(jobs));return
 t=time.monotonic()
 if args.jobs==1:
  for w in jobs:run_job(w)
 else:
  from multiprocessing import Pool
  with Pool(args.jobs) as p:list(p.imap_unordered(run_job,jobs))
 print('PASS',len(jobs),'elapsed_seconds',round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':assert __debug__;main()
