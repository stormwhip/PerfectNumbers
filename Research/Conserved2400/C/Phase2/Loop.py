"""Replicable bounded rounds: whole and Euler-reserved exact weak paths, raw public hints, ECPP verification, survivor reranking. Each round immutable files; deterministic final verifier does not import requests/sympy."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from TraceHints import *
L=HERE/'LocalTool';rnd=int(sys.argv[1]);act=sys.argv[2];source=f'loop{rnd-1}' if rnd>2 else 'trace';level=rnd-1

def prior():
 file=HERE/('TraceGrid.json' if rnd==2 else f'LoopGrid{rnd-1}.json');rows=json.loads(file.read_bytes());return [n for n,v in rows.items() if v[0]=='open']

def query():
 import requests,time
 cells=prior();old={k for f in [*(HERE.glob('LoopDB*.json')),*(HERE/k for k in ('PublicHints.json','EmitHints.json','NextHints.json','TraceDB.json'))] if f.name!=f'LoopDB{rnd}.json' for k in json.loads(f.read_bytes())};cnt=Counter()
 for n in cells:
  for plain in (False,True):
   for z,j,h in trace(n,level,plain,96 if rnd>=19 else 24):
    if h>=2 and z.bit_length()*j<4800 and f'{z}:{j}' not in old:cnt[z,j]+=min(350,h)
 fn=HERE/f'LoopDB{rnd}.json';db=json.loads(fn.read_bytes()) if fn.exists() else {};ses=requests.Session();print('round',rnd,'unfiltered targets',len(cnt),flush=True)
 for z,d in sorted(cnt,key=lambda k:(-cnt[k],k))[:450]:
  k=f'{z}:{d}'
  if k in db:continue
  v=dict(blocks(z,d-1))[d]
  try:
   r=ses.get('https://factordb.com/api',params={'query':str(v)},timeout=16);r.raise_for_status();a=r.json();fs=[[int(q),int(h)] for q,h in a['factors']];assert all(q>1 and h>0 for q,h in fs) and prod(q**h for q,h in fs)==v;db[k]={'id':a['id'],'factors':fs};fn.write_text(json.dumps(db));print(len(db),flush=True) if len(db)%50==0 else None
  except (ValueError,KeyError,AssertionError,requests.RequestException) as err:print(k,type(err).__name__,flush=True)
  time.sleep(.30)
 if not fn.exists():fn.write_text('{}')

def build(parse):
 import sympy as sp
 vs,es,ck=emitgraph(level);vs=set(vs);ed=set();ls=set()
 for k,r in json.loads((HERE/f'LoopDB{rnd}.json').read_bytes()).items():
  z,d=map(int,k.split(':'));assert z in vs and prod(a**h for a,h in r['factors'])==dict(blocks(z,d-1))[d]
  for a,h in r['factors']:
   if a in (p,s,t,19,z):continue
   if a in vs or a<2**64 and C.pc.prime64(a):ed.add((a,z))
   elif a.bit_length()<1500 and sp.isprime(a):ed.add((a,z));ls.add(a)
 if not parse:
  (L/f'Round{rnd}.gp').write_text('default(parisizemax,3000000000);\n'+'\n'.join(f'print("CERT ",{z}," ",primecert({z}));' for z in sorted(ls))+'\nquit;\n');print('round',rnd,'cert requested',len(ls),flush=True);return
 ec={}
 for line in (L/f'Round{rnd}.txt').read_text().splitlines():
  if line.startswith('CERT '):
   _,k,s0=line.split(' ',2);n=z=int(k);ds=json.loads(s0)
   for row in ds:assert row[0]==z;z=C.pc.level(*row)
   assert C.pc.prime64(z);ec[n]=ds
 (HERE/f'LoopEC{rnd}.json').write_text(json.dumps({'ec':ec,'edges':sorted((a,b) for a,b in ed if a in vs or a in ec or a<2**64 and C.pc.prime64(a))}));print('round',rnd,'accepted',len(ec),len(ed),flush=True)

def run():
 from Support import supported
 out={};ns=prior()
 for n in ns:
  out[n]=supported(n,[],[],mode=f'loop{rnd}',refine=True,plain=True);print(n,out[n],flush=True)
 (HERE/f'LoopGrid{rnd}.json').write_text(json.dumps(out));print('round',rnd,'new',sum(r[0]!='open' for r in out.values()),'initial',len(ns))
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0)
 if act=='query':query()
 elif act=='build':build(False)
 elif act=='parse':build(True)
 elif act=='run':run()
 else:raise ValueError(act)
