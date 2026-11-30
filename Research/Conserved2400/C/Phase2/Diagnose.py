"""Per-cell obstruction: exact spent tariff, off-support output and relaxed anonymous mass (non-proof diagnostic)."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *
from EmitGraph import emitgraph
from Cells import min_multiplier
from math import log10
for n in sys.argv[1:]:
 rows,T=state_rows()[n];st=C.State(rows);vs,es,ck=emitgraph('trace');rr,ed=graph(st,vs,es,T);opts=min_multiplier(st,E.basic(),rr,ed,24,T);P=prod(z**(V(st.D,z)+(V(st.D,z)%2)) for z in rr);A=(7**487-1)//(6*s*t);print(n,'T',int(log10(T)),'X',int(log10(st.X)),'res7',486-V(st.S,p),'rest',st.rows[t]-V(st.S,t),'rawD',int(log10(st.D)),'named low',int(log10(P)),'opts first',opts[:4], 'sqrtnon',gcd(A,prod(v for a,v in rows)),flush=True)
