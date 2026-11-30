"""Project only reviewed whole keys. No score, leaf count or role supplies key credit."""
from collections import Counter, defaultdict
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
PIN='144dad248cf17788bc013cd6beff6b123790b1ba'

def project(keys):
    a=json.loads((HERE.parent/'JointFrontier2400/OpenFrontier.json').read_bytes());v=json.loads((HERE/'V/Baseline.json').read_bytes())
    assert v['commit']==PIN and v['shard_to_keys']==a['ShardRemainders'] and v['key_to_shards']==a['KeyToShards']
    kk=list(map(tuple,keys));assert sorted(set(kk))==kk and all(f'{p},{e}' in a['KeyToShards'] for p,e in kk)
    old=a['ShardRemainders'];d={s:ks for s,base in old.items() if (ks:=[k for k in base if tuple(k) not in kk])};rev=defaultdict(list)
    for sh,ks in d.items():
        assert len(ks)==len(set(map(tuple,ks)))
        for p,e in ks:rev[f'{p},{e}'].append(sh)
    assert dict(rev)=={k:vs for k,vs in a['KeyToShards'].items() if tuple(map(int,k.split(','))) not in kk}
    gone=sorted(set(old)-d.keys());rows={}
    for k,b in a['ByRoot'].items():
        cells=[v for s,v in d.items() if s.startswith(f'P{k}_')];rows[k]=dict(Closed=b['Closed']+b['Open']-len(cells),Open=len(cells),Keys=sorted({e for vs in cells for _,e in vs}))
    count=dict(closed=3072-len(d),open=len(d),keys=len(rev),singleton=sum(len(x)==1 for x in d.values()),links=sum(map(len,d.values())))
    return {**a,'BaselineCommit':PIN,'ClosedShards':count['closed'],'OpenShards':count['open'],'DistinctKeys':count['keys'],'SingletonShards':count['singleton'],'NewFullKeys':keys,'NewClosedShards':gone,'ByRoot':rows,'KeyToShards':dict(rev),'ShardRemainders':d},count

if __name__=='__main__':
    assert __debug__;r=json.loads((HERE/'Results.json').read_bytes());z,c=project(r['newFullKeys']);assert r['baselineCommit']==PIN and r['counts']==c and r['newClosedShards']==z['NewClosedShards'];path=HERE/'OpenFrontier.json'
    if '--write' in sys.argv:path.write_text(json.dumps(z,indent=2)+'\n','utf8')
    if path.exists():assert json.loads(path.read_bytes())==z
    print('PASS registered exact-key set difference, both directions:',c,z['NewClosedShards'])
