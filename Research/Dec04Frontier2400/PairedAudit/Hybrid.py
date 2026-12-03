"""Bound A's hybrid packets to the independently re-enumerated full daughter domain. No discovery or A hybrid imports."""
import sys,json,gzip,re
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Domains import split;from Stock import ROOT,D,T,S,verify_summary;from Many import check
from BigPrime import prime64,PrimeRegistry
from functools import cache
ANCH=43534329360652033

def run(a,e,recursive=False):
 q=json.loads((D/'H6Receipt.json').read_bytes())['remaining'][str(a)][0];suffix='Recursive' if recursive else 'Hybrid';pkt=json.loads(gzip.decompress((D/f'KGe{a}x{e}{suffix}.json.gz').read_bytes()));pool=dict(pkt['ecpp'])
 for path in [ROOT/'Registry.json',*ROOT.glob('F2H*/*Registry.json'),*ROOT.glob('F2H8/Satellite/*Registry.json'),ROOT/'F2H8/Satellite/U10Owners.json',D/'Registry.json',D/'UsedOwners.json',D/'C2Registry.json',D/'H1Owners.json']:pool.update(json.loads(path.read_bytes())['ecpp'])
 @cache
 def reg(p):return prime64(p) if p<2**64 else str(p) in pool and PrimeRegistry({str(p):pool[str(p)]})(p)
 rows=[(19,30),(T,2),(S[2],6),(ANCH,a),(q,e)];assert all(reg(p) for p,_ in rows)
 if recursive:
  stack=[([],pkt['proof'])];native=0;floors=[]
  while stack:
   extra,node=stack.pop();tag,*rest=node
   if tag=='n':
    seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {h}\n' for p,h in rows+extra);v=verify_summary(seed,rest[0],registry=reg,depth_limit=254-len(extra),collect_open=False);assert v.proved;native+=v.closed_leaves
   elif tag=='s':
    z,_,parts=rest;assert reg(z);live,tail=split(rows+extra,z);assert set(map(int,parts))==set(live);stack.extend((extra+[(z,x)],parts[str(x)]) for x in live)
   else:
    ts,ps=rest;assert tag=='c' and all(reg(t) for t in ps);floors.append(check(a,q,e,ts,ps,extra))
  print('PASS recursive',a,e,native,floors,flush=True);return a,q,e
 z=pkt['z'];assert reg(z);dom,tail=split(rows,z);parts=pkt['parts'];assert set(map(int,parts))==set(dom);nc=0;fs=[]
 for x in dom:
  mode,data=parts[str(x)]
  if mode=='native':
   seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {h}\n' for p,h in [*rows,(z,x)]);v=verify_summary(seed,data,registry=reg,depth_limit=253,collect_open=False);assert v.proved and not v.open_leaves;nc+=v.closed_leaves
  else:
   assert mode in ('owner_cost','cost');ts,ps=data if mode=='owner_cost' else (data,[]);assert all(reg(p) for p in ps);fs.append(check(a,q,e,ts,ps,[(z,x)]))
 print('PASS',a,e,len(dom),tail,nc,fs,flush=True);return (a,q,e)
if __name__=='__main__':
 for arg in sys.argv[1:]:run(*map(int,arg.split(':')))
