"""Conditional forest discovery. Reuse donor edges, reroot on factors of exact fixed rows."""
import json,gzip,sys,hashlib,math,time
from pathlib import Path
from functools import cache
from collections import defaultdict
H=Path(__file__).resolve().parent; R=H.parents[1];sys.path.insert(0,str(H.parent/'Low'));import Check as L
sys.path.insert(0,str(R/'Nov25/Compose')); import Compose as C
A=877121779867765511;Y=388940209901; donors=defaultdict(list); ec=L.ec.copy();aux={};pq=set()
for v in [L.D0['4'],*L.D0.values()]:
    for q,z in v['best_forest']['owners']:
        q,z=int(q),int(z)
        if q not in donors[z]:donors[z].append(q)
gen=json.loads((H/'Generated.json').read_text()) if (H/'Generated.json').exists() else {}
pk=H/'Pock.json';pock=json.loads(pk.read_text()) if pk.exists() else {}
@cache
def ok(q):
    if q<2**64:return C.pc.prime64(q)
    if str(q) in pock:return True
    if str(q) in ec:return True
    if str(q) in gen:aux[str(q)]=gen[str(q)];return True
    h=hashlib.sha256(str(q).encode()).hexdigest()[:24];p=R/'NightOrder/ECPP'/(h+'.json.gz')
    if p.exists():aux[str(q)]=json.loads(gzip.decompress(p.read_bytes()));return True
    if q.bit_length()<=1200:pq.add(q)
    return False
rawbank=json.loads((H/'Bank.json').read_text()) if (H/'Bank.json').exists() else {}; ans={};queries=set();head=100;B=L.B;P=L.P

for hints in ('Factors.json','FactorHints.json'):
    if (H/hints).exists():
        for k,ff in json.loads((H/hints).read_text()).items():rawbank[k]=sorted(set(rawbank.get(k,[]))|set(ff))

def factors(q,j):
    k=f'{q} {j}';
    if k not in rawbank:queries.add((q,j))
    return [z for z in rawbank.get(k,[]) if ok(z)]

def state(b,axes,js):
    rows=[(7,18),(P,4),*zip(axes,js)];return C.State(rows,present=() if b=='neither' else [int(b)],absent={'3':[5],'5':[3],'neither':[3,5]}[b])

def bound(b,axes,js):
    s=state(b,axes,js)
    if s.conflict or s.base>B or math.prod(L.raw(z,e) for z,e in s.rows.items())>2*s.X:return [[],[],0],B+1,[]
    roots=set(int(q) for q,v in L.D0['4']['factors'])|set(s.present)
    for q,j in zip(axes,js):roots.update(factors(q,j))
    for q in tuple(donors):
        if q not in s.rows and s.D%q==0:roots.add(q)
    roots=sorted(roots-s.rows.keys()); assert all(s.D%q==0 or q in s.present for q in roots)
    used=set(roots)|set(s.rows)|set(s.bad);edges={};todo=roots[:]
    def grow():
        while todo:
            z=todo.pop(0)
            for q in donors[z]:
                if q in used or s.D%q==0 or not ok(q):continue
                used.add(q);edges[q]=z;todo.append(q)
    grow();best=0;desc=None;bestw=[]
    for iteration in range(6):
        F=C.Forest(s,roots,edges,head,record=True);v,m=F.lower()
        if v>best:
            best=v;desc=[roots,sorted(edges.items()),v.bit_length()];bestw=[] if v>B else [(q,j) for q,j,a in F.witness(m) if a>1]
        if best>B:break
        for z,j in bestw:
            for q in sorted(factors(z,j),reverse=True):
                if q not in used and s.D%q:used.add(q);edges[q]=z;todo.append(q)
        if not todo:break
        grow()
    # Lower bound from already-present exact/support/forced roots, with their least permissible exponents.
    # Strengthen conflict check by lower abundancy for unavoidable roots, rather than only exact prefix.
    num=math.prod(E for q,j in s.rows.items() for E in [L.raw(q,j)]); den=s.X
    for q in roots:
        a=max(1,L.val(s.D,q)); ex=a
        while not s.possible(q,ex,a):ex+=1
        num*=L.raw(q,ex);den*=q**ex
    if num>2*den:return [roots,[], -1],B+1,[]
    return desc,best,bestw

def pairs(b):
    rec=json.loads((H.parent/'Low/Certificate.json').read_text())['4'][b];return sorted((i,j) for z in rec['complement_groups'] for i in L.expand(z['first']) for j in L.expand(z['second']))

def main():
    out={}; all_edges=set();stats={};rawout={}
    for b in ('3','5','neither'):
        live=[]; closed=[];out[b]=[]
        for i,j in pairs(b):
            (roots,edges,bits),v,w=bound(b,[A,Y],[i,j]);out[b].append([i,j,roots,edges,bits]);(closed if v>B else live).append([i,j,bits]);all_edges.update(map(tuple,edges))
        print('branch',b,len(live),'/',len(out[b]),'minbits',min((v[-1] for v in live),default=0),'queries',len(queries),flush=True);stats[b]=live
    ed=sorted(all_edges);ids={tuple(e):i for i,e in enumerate(ed)}
    for b in out:
        for row in out[b]:row[3]=[ids[tuple(e)] for e in row[3]]
    (H/'Certificate.json').write_text(json.dumps(dict(edges=ed,rows=out,head=head),separators=(',',':'))+'\n');(H/'Live.json').write_text(json.dumps(stats,separators=(',',':'))+'\n');(H/'Extra.json').write_text(json.dumps(aux,separators=(',',':'))+'\n');(H/'Queries.json').write_text(json.dumps(sorted(queries),separators=(',',':')));(H/'Prove.json').write_text(json.dumps(sorted(pq),separators=(',',':')));print('new prime hints',len(pq))
if __name__=='__main__':main()
