"""Pure projection given independently accepted whole keys. This cannot certify a whole key.
Example (only AFTER the actual proof is accepted): python -B Project.py 7:906
"""
from Baseline import main as baseline
import json,sys
from collections import defaultdict

def project(closed):
    z=baseline();src={s:set(map(tuple,ks)) for s,ks in z['shard_to_keys'].items()};dom=set.union(*src.values());assert len(closed)==len(set(closed)) and set(closed)<=dom
    rem={s:ks-set(closed) for s,ks in src.items() if ks-set(closed)};rev=defaultdict(list)
    for s,ks in sorted(rem.items()):
        for p,e in ks:rev[f'{p},{e}'].append(s)
    assert set((s,k) for s,ks in rem.items() for k in ks)=={(s,tuple(map(int,k.split(',')))) for k,ss in rev.items() for s in ss};gone=sorted(src.keys()-rem.keys())
    return dict(proof_status='INPUT_FULL_KEYS_ARE_ASSUMPTIONS',accepted_input=closed,new_closed_shards=gone,closed_open_keys_singletons_links=[3035+len(gone),len(rem),len(rev),sum(len(ks)==1 for ks in rem.values()),sum(map(len,rem.values()))],shard_to_keys={s:sorted(ks) for s,ks in rem.items()},key_to_shards=rev)
def compare_current(keys):
    from pathlib import Path
    from Baseline import PIN
    d=project(keys);l=json.loads((Path(__file__).resolve().parent.parent/'OpenFrontier.json').read_bytes());assert l['BaselineCommit']==PIN and set(map(tuple,l['NewFullKeys']))==set(keys) and sorted(l['NewClosedShards'])==d['new_closed_shards']
    assert sorted((s,tuple(sorted(map(tuple,ks)))) for s,ks in l['ShardRemainders'].items())==sorted((s,tuple(ks)) for s,ks in d['shard_to_keys'].items())
    assert {k:sorted(ss) for k,ss in l['KeyToShards'].items()}==dict(d['key_to_shards']);assert [l[k] for k in ('ClosedShards','OpenShards','DistinctKeys','SingletonShards')]==d['closed_open_keys_singletons_links'][:4]
    old=baseline()['by_root'];assert set(old)==set(l['ByRoot']) and l['TotalShards']==3072 and len(l['NewFullKeys'])==len(keys)
    for p,v in l['ByRoot'].items():
        current={s:ks for s,ks in d['shard_to_keys'].items() if all(q==int(p) for q,e in ks)};assert v==dict(Keys=sorted({e for ks in current.values() for q,e in ks}),Open=len(current),Closed=old[p]['Closed']+old[p]['Open']-len(current))
    print('PASS current two-way plus per-root ledger',d['new_closed_shards'],d['closed_open_keys_singletons_links']);return d
if __name__=='__main__':
    assert __debug__
    ks=[tuple(map(int,k.split(':'))) for k in sys.argv[1:] if not k.startswith('--')]
    if '--current' in sys.argv:compare_current(ks)
    else:print(json.dumps(project(ks),indent=2))
