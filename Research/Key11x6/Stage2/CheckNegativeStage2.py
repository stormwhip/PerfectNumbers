"""Guard the new verifier against prefix and child-coverage tampering."""
import sys,json,time
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
H=Path(__file__).resolve().parent
s=spec_from_file_location('Stage2',H/'VerifyStage2.py');m=module_from_spec(s);s.loader.exec_module(m)
v=m.V
if len(sys.argv)>1:
    repo=Path(sys.argv[1])
else:
    repo=next((p for p in H.parents if (p/'Research/Nov25/Compose/Compose.py').is_file()),H.parents[2]/'run_overnight/20261201T045645Z/repo')
v.bind(repo);v.DEAD=time.time()+120
r=json.loads((H/'Deep150s12.json').read_bytes()); rows=list(map(tuple,r['rows'])); pr=tuple(r['pr']);ab=tuple(r['ab']);ck=v.Verify(r.get('pocklington',{}),r.get('ecpp',{})); d=r['proof']; a,b=d['domain'],d['aux_closed']
for i,(q,k) in enumerate(rows[2:],2):assert k in v.independent_dom(rows[:i],q,pr,ab)[0]
assert 2 not in v.independent_dom(rows[:3], rows[3][0],pr,ab)[0] or rows[3][1]!=2
bad=dict(d,domain=a[:-1]); dup=dict(d,aux_closed=b+[b[0]])
for x in (bad,dup):
    try:ck.verify(rows,pr,ab,x,allow_partial=True)
    except AssertionError:pass
    else:raise AssertionError('changed domain or duplicated auxiliary cell accepted')
try:v.certify_ban5([(11,6),(45319,4)],(),())
except AssertionError:pass
else:raise AssertionError('false standalone no-5 hypothesis accepted')
print('PASS wrong domain, duplicate cell, and unjustified 5 ban rejected')
