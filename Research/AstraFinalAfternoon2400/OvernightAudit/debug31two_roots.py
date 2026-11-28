import gzip,json,sys
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
T=Path('Research/AstraFinalAfternoon2400/ThirtyOne')
d=json.loads(gzip.decompress((T/'Certificate2Followup131.json.gz').read_bytes()))
P=((31,2),); BANS=(19,7,11); Q=331
def bad_roots(rows,roots):
    s=L.State(rows); live,X,D,n=L.exact_state(rows,BANS)
    return live,X,D,s.D,[r for r in roots if s.D%r and D%r==0]
def walk(row,node):
    if node is None: return
    if node['type']=='forest':
        roots=node['roots']; br=bad_roots(row,roots)
        if br:
            print('FAIL ROW',tuple(row),'roots',roots,'notcompelled',br)
            print('  State.D',str(s.D)[:80],'exactD',str(D)[:80],'live',live)
            raise SystemExit
    elif node['type']=='split':
        q=int(node['q'])
        kids,tl=L.child_domain(tuple(row),BANS,q)
        for f,ch in node['cases'].items():
            walk(row+((q,int(f)),),ch)
for f,n in d['cases'].items():
    walk(list(P)+[(331,int(f))],n)
print('all forest roots compelled in my State.D')
