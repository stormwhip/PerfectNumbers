"""Offline pure-integer forest on the genuine 157 remaining q^6 two-coordinate cells of 19^46. Preserves optional Euler in its one allowed branch using existing reviewed Compose.Lower."""
from pathlib import Path
import json,sys,gzip
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *
J=R/'AstraFinalAfternoon2400/Overnight1946/Certificate.json';hist=json.loads(J.read_bytes());q,g0,g1,D=(int(hist['inputs'][k]) for k in ('q','A6','A10','D'));NNEW=1609126413025321
@cache
def dom46():
 done={(x['f'],x['g']) for x in hist['joint_exclusions']};names=[(f,g) for f in range(2,30,2) for g in range(2,36,2) if (f,g) not in done];assert len(names)==157;return names
@cache
def extras():
 pack=json.loads((HERE/'Q46.json').read_bytes());ec=pack['ec'];edges=list(map(tuple,pack['edges']));vs,ee,prime=emitgraph(True);labels=set(vs)|{NNEW}|set(pack['roots'])|{a for a,b in edges}
 @cache
 def ck(z):
  if str(z) in ec:
   v=z
   for row in ec[str(z)]:assert row[0]==v;v=C.pc.level(*row)
   assert C.pc.prime64(v);return True
  return prime(z)
 assert ck(NNEW) and sig(q,6)%NNEW==0;return sorted(labels),sorted(set(ee)|set(edges)),ck

def ordinary(f,g,head=32):
 st=C.State([(19,46),(q,6),(g0,f),(D,g)]);assert not st.fixed_euler
 if st.conflict or st.base>B or st.S>2*st.X:return 'direct',None
 vs,ee,ck=extras();rr,ed=graph(st,vs,ee,1);C.validate_forest(st,rr,ed,head,ck);v=C.Forest(st,rr,ed,head).lower()[0];return ('closed' if v>B else 'open'),len(str(v))-1
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);d={}
 for f,g in dom46():
  n=f'{f},{g}';d[n]=ordinary(f,g);print(n,d[n],flush=True) if d[n][0]!='open' else None
 (HERE/'Other46.json').write_text(json.dumps(d));print('wins',sum(r[0]!='open' for r in d.values()),len(d))
