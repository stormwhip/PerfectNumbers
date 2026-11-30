"""Verify net (7,12) improvements, reusing the already justified support/forest kernel but not any (7,34) price."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent)];from Domain import space
from Split import *
@cache
def states():return space()
@cache
def packet(name):
 rec=json.loads((HERE/name).read_bytes());ec=A.Recheck(rec['ecpp'],{});ps=set(rec['primes']);assert all(ec.prime(p) for p in ps);sm=context()[2];return rec,lambda p:p in ps or p in sm or historical_prime(p)

def run(name,key):
 d,ck=packet(name);row=d['rows'][key];pk=states()[key];assert all(ck(p) for p,k in pk);pool=row['pool'];assert len(set(pool))==len(pool) and all(ck(p) and p!=19 and p not in dict(pk) and p not in row['forced'] for p in pool)
 U={str(i) for i in range(1<<len(pool))};allowed={i for i in U if key!='42,2,0' or not any(p==3 and int(i)>>j&1 for j,p in enumerate(pool))};assert set(row['cases'])==allowed
 for k,r in row['cases'].items():
  pos={p for j,p in enumerate(pool) if int(k)>>j&1};one(pk,row['forced'],r,pos,set(pool)-pos,ck)
 print('PASS',key,flush=True)
if __name__=='__main__':
 import argparse
 a=argparse.ArgumentParser();a.add_argument('name');a.add_argument('--jobs',type=int,default=1);a.add_argument('--key');args=a.parse_args();assert __debug__;rec,ck=packet(args.name);keys=[args.key] if args.key else list(rec['rows'])
 if args.jobs==1:
  for k in keys:run(args.name,k)
 else:
  from multiprocessing import Pool
  with Pool(args.jobs) as pool:pool.starmap(run,[(args.name,k) for k in keys])
