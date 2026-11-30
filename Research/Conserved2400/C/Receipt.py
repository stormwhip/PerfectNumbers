"""Replay the published 7:486 slice reductions or rebuild the explicit full residual. No discovery and no external packages."""
from pathlib import Path
import sys,json,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent));from SplitCell import *

def build():
 modes=[('base','BatchRank.json'),('rich','RichRank.json'),('layer','LayerRank.json'),('plus','PlusRank.json')];dom=set(state_rows());assert len(dom)==538 and len(BASE)==6 and len(states(7))==544 and len(dom|set(BASE))==544
 tabs={k:json.loads((H/f).read_bytes()) for k,f in modes};assert all(set(tabs[k])==dom for k in ('base','rich','layer'));assert set(tabs['plus'])<=dom
 ranked=[];closed={};splits={};quota=json.loads((H/'QuotaRank.json').read_bytes()) if (H/'QuotaRank.json').exists() else {};assert set(quota)<=dom
 for file in sorted(H.glob('Split*x*.json')):
  rec=json.loads(file.read_bytes());assert rec['cell'] in dom
  if all(w for f,g,c,w in rec['leaves']):splits[rec['cell']]=file.name
 for n in state_rows():
  vals={k:d[n] for k,d in tabs.items() if n in d};valid=[k for k in ('layer','plus','rich','base') if k in vals and vals[k][-1]]
  if valid:closed[n]=valid[0]
  elif n in quota and quota[n][-1]:closed[n]='quota'
  elif n in splits:closed[n]=splits[n]
  best=max([v[0] for v in vals.values()]+([quota[n][1]] if n in quota else []));ranked.append([n,best,2400-best,closed.get(n)])
 ranked.sort(key=lambda a:(-a[1],tuple(map(int,a[0].split(',')))));left=[a[0] for a in ranked if not a[3]];axes=lambda ns:[sorted({int(n.split(',')[k]) for n in ns}) for k in range(2)];old=axes(dom);new=axes(left)
 return {'domain':538,'closed':closed,'specific_splits':splits,'left':left,'cleared_projection':[sorted(set(a)-set(b)) for a,b in zip(old,new)],'ranking':ranked,'stage_closed':{k:sum(a[-1] for a in v.values()) for k,v in tabs.items()}}

def check(names,receipt):
 assert __debug__;sys.set_int_max_str_digits(0);assert receipt==build()
 for n in names:
  k=receipt['closed'][n]
  if k.endswith('.json'):
   rec=json.loads((H/k).read_bytes());assert rec==json.loads(json.dumps(split(n,rec['pivot'],rec['head']))) and all(w for f,g,c,w in rec['leaves']);print('PASS',n,k,len(rec['leaves']),flush=True)
  elif k=='quota':
   from Quota import quota
   ww,_,_,_=json.loads((H/'QuotaRank.json').read_bytes())[n];w,c=quota(n,{int(z):v for z,v in ww.items()});assert w>B**2;print('PASS',n,k,(len(str(w))-1)//2,flush=True)
  else:
   w,c=batch(n,rich={'base':False,'rich':True,'layer':'layer','plus':'plus'}[k]);assert w>B;print('PASS',n,k,len(str(w))-1,flush=True)
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);p=argparse.ArgumentParser();p.add_argument('--build',action='store_true');p.add_argument('names',nargs='*');a=p.parse_args();file=H/'Result.json'
 if a.build:
  r=build();file.write_text(json.dumps(r,ensure_ascii=False,indent=1));print('closed',len(r['closed']),'remaining',len(r['left']),r['cleared_projection'],r['stage_closed'])
 else:
  r=json.loads(file.read_bytes());check(a.names or r['closed'],r);print('PASS',len(a.names or r['closed']),len(r['left']))
