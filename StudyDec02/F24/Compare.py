"""Cold-validate alternative support routes and ablations for the seventh branch."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Verify24 import *
from collections import Counter
newproof=new['proof'];st=V.C.State(rows+[(P,6)]);roots=newproof['roots'];owners=newproof['owners'];hd=newproof['head'];assert not st.conflict
# Drop a parent and prune all orphan descendants before recalculating U.
def measure(omit=(),n=None):
 seen=set(roots);out=[]
 for q,z in owners[:n]:
  if z in seen and z not in omit:out.append((q,z));seen.add(q)
 return V.floor(V.C.Forest(st,roots,out,hd).lower()[0])
assert measure()==newproof['floor'];print('round 0, 12, 13',measure(n=0),measure(n=313),measure());print('final 29 child edges; single-parent pruning',sorted((measure([z]),z) for z in roots));print('last round new',owners[313:])
for name,pr,ab in [('no3',(),(3,)),('has3',(3,),(5,))]:
 d=json.loads((H/f'Focus_{name}_0.json').read_bytes());ck=V.Verify({**old['pocklington'],**d['pock']},old['ecpp']);
 if pr:V.certify_ban5(rows+[(P,6)],pr,())
 print('support',name,ck.verify(rows+[(P,6)],pr,ab,d['cert']),flush=True)
# Each axis child independently verified, even though already redundant now.
z=34934131988998599136051;rs=rows+[(P,6)];fs,tail=V.independent_dom(rs,z,(),());assert fs==list(range(2,37,2)) and tail==74
A=json.loads((H/'Axis2_36.json').read_bytes());B0=json.loads((H/'Axis2_26.json').read_bytes());ck=V.Verify({**old['pocklington'],**A['pock'],**B0['pock']},old['ecpp']);assert ck.prim.prime(z)
for k in fs:
 c=(B0 if k<=26 else A)['records'][str(k)]['certificate'];print('axis',k,ck.verify(rs+[(z,k)],(),(),c))
