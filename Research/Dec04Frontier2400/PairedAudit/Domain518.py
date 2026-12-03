"""Confirm direct Q525 inheritance of Q518's seventeen inclusive supplier tiles, with both roughnesses."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent));import DualCensus as z

def run():
 z.Q=10**518;z.K=10**190;d=json.loads((z.L/'Scope190Q518.json').read_bytes());prev=z.L/'Budget170Q525.json';assert d['prior']==hashlib.sha256(prev.read_bytes().replace(b'\r\n',b'\n')).hexdigest();old={tuple(r['key']):r['interval'] for r in json.loads(prev.read_bytes())['parts']};c=z.envelope(103,z.C,5*10**12,79*10**11);assert not c;bins=z.envelope(269,z.A,79*10**11,5*10**12);assert set(bins)=={tuple(t['key']) for t in d['parts']};count=0
 for p in d['parts']:
  k=tuple(p['key']);lo,hi=bins[k];assert tuple(p['span'])==(lo,hi);x=max(lo,min(hi,old[k][1])+1) if k in old else lo;assert p['gap']==([x,hi] if x<=hi else None)
  for row in (r for r in d['tests'] if tuple(r['key'])==k):
   a,b=row['span'];assert a==x and a<=b<=hi and row['result']['excluded'] and row['result']['tested']==0 and row['result']['candidates']<=10**8;x=b+1;count+=1
  assert x==hi+1
 assert count==len(d['tests'])==17;print('PASS Q518',len(bins),count,sum(t['result']['candidates'] for t in d['tests']))
if __name__=='__main__':run()
