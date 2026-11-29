"""Re-root already known forest labels at the expensive exact components."""
import sys,json,gzip
from pathlib import Path
from math import prod
CWD=Path(__file__).resolve().parent;HY=CWD.parents[1]/'Hybrid';sys.path.insert(0,str(HY));from Grow31 import C,FastForest,B
T=1176672733;R=96458743;Z=349471
S0=[(19,276),(T,2)]; SR=[(3301,2),(74149,2),(R,22)]; SZ=[(Z,30)]

def run():
    sets=[json.loads((HY/'Intense/whole-2.json').read_bytes()),json.loads((HY/'Intense/whole-8.json').read_bytes())]; other=sorted((HY/'Deep').glob('*.json'))+sorted((HY/'Partitions').glob('whole-2*.json'));sets+= [json.loads(path.read_bytes()) for path in other]; pool={};V=set()
    for d in sets:
        V.update(d['roots']);
        for p,z in d['owners']:pool.setdefault(z,set()).add(p);V.update((p,z))
    results=[]
    for names in (SR,SZ,SR+SZ):
        rows=S0+names;s=C.State(rows);roots=sorted(p for p in V if p not in s.rows and s.D%p==0);seen=set(roots);todo=roots.copy();edges=[]
        while todo:
            z=todo.pop()
            for p in sorted(pool.get(z,())):
                if p not in seen and p not in s.rows and p not in s.bad:
                    seen.add(p);todo.append(p);edges.append([p,z])
        ff=FastForest(s,roots,edges,192,record=True);v,m=ff.lower();ws=list(ff.witness(m)); print(rows, 'bound',len(str(v))-1, 'roots',roots,'#',len(edges),'witness',[(z,h) for z,h,_ in ws][:100], flush=True)
        label='rz' if len(names)==4 else 'r' if len(names)==3 else 'z'
        d=dict(rows=rows,roots=roots,owners=edges,head=192,floor=len(str(v))-1)
        (CWD/(label+'.json')).write_text(json.dumps(d,separators=(',',':')))
if __name__=='__main__':sys.set_int_max_str_digits(0);run()
