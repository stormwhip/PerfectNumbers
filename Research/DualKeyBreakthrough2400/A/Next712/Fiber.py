"""One more true pivot on the hard (7,12) rows. Distinct from a parent prefix and from a Cartesian product of projections."""
import sys,json
from pathlib import Path
NB=Path(__file__).resolve().parent;sys.path[:0]=[str(NB),str(NB.parent)];from Check import *

def runfiber(name,key,j=None):
 d,ck=packet(name);p=states()[key];v=d['rows'][key];z=v['pivot'];assert ck(z);bad=(19,3) if key=='42,2,0' else (19,);opts,t=A.child_domain(p,bad,z);assert t==v['tail'] and set(v['direct'])==set(map(int,opts)) and set(v['closed'])<=set(opts)
 js=[str(j)] if j is not None else list(v['closed'])
 for jj in js:
  x=opts[jj];s=A.C.State(x);row=v['closed'][jj];pp=row['pool'];force=row['forced'];assert len(set(pp))==len(pp) and all(ck(q) and q not in dict(x) and q not in force and q!=19 for q in pp);dom={str(i) for i in range(1<<len(pp)) if key!='42,2,0' or not any(qq==3 and i>>b&1 for b,qq in enumerate(pp))};assert set(row['cases'])==dom
  for ms,c in row['cases'].items():
   pos={q for i,q in enumerate(pp) if int(ms)>>i&1};one(x,force,c,pos,set(pp)-pos,ck)
 print('FIBER PASS',key,j if j is not None else len(js),flush=True)
if __name__=='__main__':
 assert __debug__;import argparse
 a=argparse.ArgumentParser();a.add_argument('file');a.add_argument('--jobs',type=int,default=1);args=a.parse_args();d,_=packet(args.file);work=[(args.file,key,j) for key,v in d['rows'].items() for j in v['closed']];
 if args.jobs>1:
  from multiprocessing import Pool
  with Pool(args.jobs) as p:p.starmap(runfiber,work)
 else:
  for item in work:runfiber(*item)
