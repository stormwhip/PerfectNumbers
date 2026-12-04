"""Reconstruct the single-key update, with both incidence maps and census. Only generate after proof replay."""
import csv,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;root=H.parents[1]
SOURCE='StudyDec02/Key11x6/OpenFrontier.json';SHARD='P7_I00007';KEY=[7,18]

def load(p):return json.loads(p.read_bytes())

def project():
    old=load(root/SOURCE);before=old['ShardRemainders'];inv=old['KeyToShards'];assert before[SHARD]==[KEY] and inv['7,18']==[SHARD]
    assert (old['closed'],old['open'],old['distinctKeys'],old['singletonShards'],old['shardKeyEdges'])==(3040,32,39,26,42)
    rem={s:ks for s,ks in before.items() if s!=SHARD}; rev={}
    for s,ks in rem.items():
        for p,e in ks:rev.setdefault(f'{p},{e}',[]).append(s)
    assert {k:sorted(v) for k,v in rev.items()}=={k:sorted(v) for k,v in inv.items() if k!='7,18'}
    with (root/'Research/FermatRootValuation/Results.csv').open(encoding='utf-8',newline='') as f:cat=list(csv.DictReader(f))
    catalog={r['shard']:r for r in cat};assert len(catalog)==len(cat)==3072 and catalog[SHARD]['d']=='18' and catalog[SHARD]['p']=='7' and catalog[SHARD]['mode']=='divisor'
    assert rem.keys()<=catalog.keys();num=len(rem);single=sum(len(v)==1 for v in rem.values());edges=sum(map(len,rem.values()))
    result={'BaselineCommit':'36722a75b2e8566fa4fb1dd1658811d30315a7e8','Source':SOURCE,'GlobalStatus':'INCOMPLETE_FRONTIER','TotalShards':len(cat),'ClosedShards':len(cat)-num,'OpenShards':num,'DistinctKeys':len(rev),'SingletonShards':single,'ShardKeyEdges':edges,'NewFullKeys':1,'NewClosedShards':1,'NewKeys':[KEY],'NewShards':[SHARD],'Evidence':'Research/P7I00007/Closure.md','KeyToShards':rev,'ShardRemainders':rem}
    assert (result['ClosedShards'],num,len(rev),single,edges)==(3041,31,38,25,41)
    return result

if __name__=='__main__':
    assert __debug__
    f=load(H/'Frontier.json');assert f['open']==[] and f['new_complete']==f['previous_open'] and f['key_closed'] and f['shard_closed']
    result=project();p=H/'OpenFrontier.json'
    if sys.argv[1:]==['--write']:p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:assert not sys.argv[1:] and result==load(p)
    print('Singleton removal only: 3041/3072 closed, 31 open shards, 38 keys, 25 singleton shards, 41 edges.')
