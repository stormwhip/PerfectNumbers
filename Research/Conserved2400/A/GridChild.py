"""Explore/replay one final specified true 7:486 child. All writes stay under A."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'Lead'));import GridDual as G
D=G.D;B=G.B;Z=G.Z;P2=H.parent/'C'/'Phase2';sys.set_int_max_str_digits(0)
def warm():
 return {3:7,127:7,103:7,**{p:2 for p in (61,223,4231,4027,41,1093,727,607,577,23,421,373,337,331,313,307,211,113,109,79,71,53,37,29)}}
def model(extra=(),mode='spec18',head=96):return D.Model('2,2',mode,9,((Z,2),*extra),head=head)
if __name__=='__main__':
 assert __debug__;m=model();w=warm();assert set(w)<=m.labels;v,_=m.solve(w);assert v>B**8;print('PASS 7:486 (2,2) Z^2 mask9, spec18 head96 floor', (len(str(v))-1)//8,flush=True)
 for mask in (1,5):
  rec=json.loads((H/f'GridZ10-{mask}.json').read_text());assert rec['extra']==[] and rec['mode']=='spec18' and rec['head']==96;W={int(p):x for p,x in rec['weight'].items()};m=D.Model('2,2','spec18',mask,((Z,10),),head=96);assert set(W)<=m.labels;v,_=m.solve(W);assert v>B**8;print('PASS 7:486 (2,2) Z^10 mask',mask,'floor',(len(str(v))-1)//8,flush=True)
