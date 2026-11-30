"""Optionally enumerate exceptionally small exact-Euler rays using n+1 congruences, including the direct ordinary-emitter and allocation bounds; no unbounded Euler search."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from EmitGraph import emitgraph
from math import prod

def inspect(n):
 rows,T=state_rows()[n];st=C.State(rows);vs,ed,pr=emitgraph(True);roots,e=graph(st,vs,ed,T);d0=st.base*prod(z**(2-(V(st.D,z)%2==0)*2) if False else (z if V(st.D,z)%2 else 1) for z in roots);return len(str(B//d0))-1,len(str(T))-1,len(str(B//(d0*T)))-1
if __name__=='__main__':
 d=json.loads((HERE/'EmitPlusGrid.json').read_bytes());print(sorted([(inspect(n),n) for n,row in d.items() if row[0]=='open'])[:20])
