import gzip,json,sys
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
T=Path('Research/AstraFinalAfternoon2400/ThirtyOne')
d=json.loads(gzip.decompress((T/'Certificate2Followup131.json.gz').read_bytes()))
rows=((31,2),(331,12)); node=d['cases']['12']
# find the forest node for this row
def find(row,node):
    if node is None: return None
    if node['type']=='forest': return node if tuple(row)==rows else None
    if node['type']=='split':
        q=int(node['q'])
        for f,ch in node['cases'].items():
            r=find(row+[(q,int(f))],ch)
            if r: return r
    return None
n=find([(31,2),(331,12)],node); print('node found',bool(n))
s=L.State(rows); roots=n['roots']; owners=[tuple(x) for x in n['owners']]; head=n['head']
K=set(roots); parents=dict(owners); V=K|set(parents)
print('len checks',len(parents)==len(owners),len(K)==len(roots),not K&set(parents))
print('root compelled all',all(s.D%q==0 or q in s.present for q in K))
bad_owner=[(q,z) for q,z in owners if not (s.D%q) or (q in s.present) or z not in V]
print('owner issues',len(bad_owner),bad_owner[:3])
print('D bits',s.D.bit_length())
# cycle
kids={q:[] for q in V}
for q,z in owners: kids[z].append(q)
seen=set();queue=list(K);err=None
while queue:
    z=queue.pop()
    if z in seen: err='repeat';break
    seen.add(z); queue.extend(kids[z])
print('reach',seen==V,'err',err,'V',len(V),'seen',len(seen))
