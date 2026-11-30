"""Independent direct domain recovered from old-history mapping and exact sigma; prove the two large labels by frozen ECPP arithmetic only."""
from pathlib import Path
import sys,json
from math import isqrt
v=Path(__file__).resolve().parent;sys.path.insert(0,str(v));from Frozen import domain,sig
sys.path.insert(0,str(v.parents[1]/'NightFive/Release')) if False else None
sys.path.insert(0,str(v.parents[1]/'NightSevenForest/Release'));import PrimeCheck as pc

def proof(q,cert):
 if q<2**64:assert pc.prime64(q);return
 for row in cert:assert row[0]==q;q=pc.level(*row)
 assert pc.prime64(q)
if __name__=='__main__':
 z=json.loads((v.parent/'E/Domain.json').read_bytes());t=sig(19,30);proof(t,z['pivot_ecpp']);fs,end=domain([(19,30)],t,());assert sorted(fs)==z['first_domain'] and end==62;assert set(z['historical_closed']).isdisjoint(z['open_first']) and fs-set(z['historical_closed'])==set(z['open_first'])=={1,2,12,18}
 for f in z['open_first']:
  r=z['fibers'][str(f)];q=int(r['second_pivot']);proof(q,r.get('second_pivot_ecpp',[]));s,h=domain([(19,30),(t,f)],q,());assert sorted(s)==r['H'] and h==r['tail_first_h'];print(f,q,len(s),h)
