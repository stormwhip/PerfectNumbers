"""Project the sole P19_I00006 closure; require final whole-key replay receipt."""
from collections import defaultdict
import argparse,csv,json
from hashlib import sha256
from pathlib import Path

H=Path(__file__).resolve().parent
R=H.parent
SOURCE='Research/P7I00007/OpenFrontier.json'
PIN='7fc7f4e28d5ecd0c77893202479f54ae2ffae49db057cd5ee2f5cc756a407ea4'
SHARD='P19_I00006'
KEY=[19,18]


def load(path):return json.loads(path.read_bytes())


def incidence(rem):
    rev=defaultdict(list)
    for shard,keys in rem.items():
        assert keys and len(keys)==len(set(map(tuple,keys)))
        for p,e in keys:rev[f'{p},{e}'].append(shard)
    return {k:sorted(v) for k,v in rev.items()}


def project():
    source=(R.parent/SOURCE).read_bytes().replace(b'\r\n',b'\n')
    assert sha256(source).hexdigest()==PIN
    old=json.loads(source)
    before=old['ShardRemainders']; reverse=old['KeyToShards']
    assert incidence(before)==reverse and before[SHARD]==[KEY] and reverse['19,18']==[SHARD]
    with (R/'FermatRootValuation/Results.csv').open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    catalog={r['shard']:r for r in rows}
    rec=catalog[SHARD]
    assert len(catalog)==len(rows)==3072 and (rec['p'],rec['d'],rec['mode'])==('19','18','divisor')
    def census(rem,rev):
        assert rem.keys()<=catalog.keys()
        return (len(rows)-len(rem),len(rem),len(rev),sum(len(ks)==1 for ks in rem.values()),sum(map(len,rem.values())))
    assert census(before,reverse)==(3041,31,38,25,41)
    after={s:ks for s,ks in before.items() if s!=SHARD}
    rev=incidence(after)
    assert rev=={k:v for k,v in reverse.items() if k!='19,18'}
    counts=census(after,rev)
    assert counts==(3042,30,37,24,40)
    numbers=dict(zip(('ClosedShards','OpenShards','DistinctKeys','SingletonShards','ShardKeyEdges'),counts))
    return dict(BaselineCommit='1e355144a610c172ce10f0c9dd56f81965b2a24d',Source=SOURCE,GlobalStatus='INCOMPLETE_FRONTIER',
                TotalShards=len(catalog),**numbers,NewFullKeys=1,NewClosedShards=1,NewKeys=[KEY],
                NewShards=[SHARD],Evidence='Research/P19I00006/Closure.md',KeyToShards=rev,ShardRemainders=after)


def accepted():
    frontier=load(H/'Frontier.json')
    assert frontier['key']==KEY and frontier['shard']==SHARD and frontier['open']==[]
    assert frontier['key_status']==frontier['shard_status']=='PROVED'
    receipt=[json.loads(line) for line in (H/'Receipt.jsonl').read_text(encoding='utf-8').splitlines()]
    last=receipt[-1]
    assert last['key']==KEY and last['shard']==SHARD and last['open']==[]
    assert last['new_whole_fibers']==frontier['initial_open'] and last['historical_whole_fibers']==frontier['historical_covered']
    baseline,= [x for x in receipt[:-1] if x['replayed']=='ReplayBaseline.py']
    assert baseline['results'][0]['shard_remaining']==[KEY]
    t18,=[x for x in receipt[:-1] if x['replayed']=='Middle/T18/Join.py']
    entry=t18['results'][-1]
    assert (entry['key'],entry['t'],entry['status'])==(KEY,18,'PROVED')
    assert entry['whole_fiber'] is True and entry['whole_t_fiber_closed'] is True
    assert entry['remaining_exact_satellite']==[] and entry['open_descendants']=={}
    assert entry['closed_exact_satellite_union']==entry['arithmetic_live_exact_satellites']==[f for f in range(1,89) if f%4!=3]


if __name__=='__main__':
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true')
    opts=parser.parse_args()
    accepted(); expected=project();dest=H/'OpenFrontier.json'
    if opts.write:dest.write_text(json.dumps(expected,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:assert expected==load(dest)
    print('Singleton removal: 3042/3072 closed, 30 open shards, 37 keys, 24 singleton shards, 40 edges.')
