"""Tiny independent count/metric audit (stdlib); no search imports."""
from pathlib import Path
import json
H=Path(__file__).resolve().parent
tr=json.loads((H/'Training.json').read_bytes());print('Training',len(tr['rows']),'actions;',sum(x['childPrefixCensored'] for x in tr['rows']),'prefix-censored')
sets=[]
for stage in ('history','blind'):
    r=[json.loads(line) for line in (H/(stage+'.jsonl')).read_bytes().splitlines()];print(stage)
    groups={x['policy']:{v['id'] for v in r if v['policy']==x['policy']} for x in r};assert set(groups)==set('ABCD') and all(set(t)==groups['A'] for t in groups.values());assert len(r)==4*len(groups['A']);sets.append({k.partition(':')[0]+':'+k.split(':')[1] for k in groups['A']})
    for a in 'ABCD':
        z=[x for x in r if x['policy']==a];es=[e for x in z for e in x['events']];print(a,'CPU/wall',*(round(sum(x[k] for x in z),5) for k in ('cpu','wall')),'wins',sum(x['win'] is not None for x in z),'events',len(es),'incomplete splits',sum(not e['out']['done'] for e in es),'crossings',sum(e['censored'] for e in es),'sum gap bits',round(sum(x['bestGap'] for x in z),3));assert all(not e['out']['closed'] or e['out']['done'] for e in es)
trainkeys={':'.join(v['id'].split(':')[:2]) for v in tr['rows']};assert not (sets[0]&sets[1] or trainkeys&sets[0] or trainkeys&sets[1]);print('PASS key disjointness and split completion invariants')
for prefix in ['Follow','Hint']:
    if not (H/(prefix+'D.json')).exists():continue
    for a in 'ABCD':
        x=json.loads((H/(prefix+a+'.json')).read_bytes());print(prefix+a,x['initialFloor'],x['finalFloor'],x['cpu'],x['wall'],x['halt'],x['censored'])
