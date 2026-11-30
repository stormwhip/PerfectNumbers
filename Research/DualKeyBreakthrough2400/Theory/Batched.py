"""Parallel exact crossed-window audit; each cubic 31-depth belongs to one residue class only."""
import sys,json,multiprocessing as mp
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Capacity import audit

def work(args):
 f,n,i=args;z=audit(f,cross_mode=True,section=(i,n));assert not z['deferred'];print('batch',i,z['queries'],flush=True);return z
if __name__=='__main__':
 assert __debug__;f=int(sys.argv[1]);n=int(sys.argv[2]);assert n>=1
 with mp.Pool(n) as pool:rows=pool.map(work,[(f,n,i) for i in range(n)])
 z=dict(f=f,queries=sum(r['queries'] for r in rows),completed=sum(r['completed'] for r in rows),tested=sum(r['tested'] for r in rows),deferred=[]);z['empty_boxes,linear_forms,_']=[sum(r['empty_boxes,linear_forms,_'][i] for r in rows) for i in range(3)]
 print(z);path=H/f'Capacity{f}.json'
 if '--record' in sys.argv:path.write_text(json.dumps(z,indent=1)+'\n',encoding='utf8')
 else:assert json.loads(path.read_bytes())==z
