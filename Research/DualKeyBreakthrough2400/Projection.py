"""Reconstruct the canonical relation from pinned historical rows, not the displayed counts."""
import csv
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PIN='32fec6a0cdc70ac96ed735ed4d9f33f792b2554b'

def blob(path):
    return subprocess.check_output(['git','cat-file','blob',f'{PIN}:{path}'],cwd=ROOT)

def reconstruct(full=()):
    census=list(csv.DictReader(blob('Research/FermatRootValuation/Results.csv').decode('utf-8-sig').splitlines()))
    rows={r['shard']:r for r in census}
    assert len(rows)==len(census)==3072
    prior=json.loads(blob('Research/JointFrontier2400/Shared/Frontier.json'))['rows']
    edges=[(s,tuple(x['key'])) for x in prior for s in x['shards']]
    assert len(edges)==len(set(edges))==51
    edges=set(edges)
    for key in [(19,432),(7,486),(7,906)]:
        delta={r for r in edges if r[1]==key}
        assert len(delta)==1
        edges-=delta
    old=json.loads(blob('Research/Conserved2400/OpenFrontier.json'))
    assert edges=={(s,tuple(k)) for s,ks in old['ShardRemainders'].items() for k in ks}
    assert edges=={(s,tuple(map(int,k.split(',')))) for k,ss in old['KeyToShards'].items() for s in ss}
    assert len(full)==len(set(full)) and set(full)<={k for _,k in edges}
    before={s for s,_ in edges}
    by_key,by_shard=defaultdict(list),defaultdict(list)
    for sh,(p,e) in sorted(edges):
        r=rows[sh]; d=int(r['d'])
        assert int(r['p'])==p and (e==d or r['mode']=='divisor' and (e+1)%(d+1)==0)
        if (p,e) not in full:
            by_key[f'{p},{e}'].append(sh); by_shard[sh].append([p,e])
    return dict(commit=PIN,counts=dict(closed=3072-len(by_shard),open=len(by_shard),keys=len(by_key),singleton=sum(len(v)==1 for v in by_shard.values()),links=sum(map(len,by_shard.values()))),newClosedShards=sorted(before-by_shard.keys()),keyToShards=dict(by_key),shardRemainders=dict(by_shard))

def ledger(full=()):
    """Emit a Dashboard-compatible ledger after removing the keys in `full`."""
    rel=reconstruct(full)
    counts=rel['counts']
    census=list(csv.DictReader(blob('Research/FermatRootValuation/Results.csv').decode('utf-8-sig').splitlines()))
    owner={r['shard']:int(r['p']) for r in census}
    byroot={}
    for q,n in sorted(Counter(owner.values()).items()):
        open_shards=[s for s in rel['shardRemainders'] if owner[s]==q]
        byroot[str(q)]=dict(Closed=n-len(open_shards),Open=len(open_shards),
                            Keys=sorted({e for s in open_shards for _,(p,e) in [(0,x) for x in rel['shardRemainders'][s]] if p==q}))
    return dict(
        BaselineCommit=PIN, GlobalStatus='INCOMPLETE_FRONTIER',
        TotalShards=len(owner), ClosedShards=counts['closed'], OpenShards=counts['open'],
        DistinctKeys=counts['keys'], SingletonShards=counts['singleton'],
        NewFullKeys=[list(k) for k in full], NewClosedShards=rel['newClosedShards'],
        KeyToShards=rel['keyToShards'], ShardRemainders=rel['shardRemainders'],
        ByRoot=byroot, Links=counts['links'])

if __name__=='__main__':
    assert __debug__
    args=[a for a in sys.argv[1:] if not a.startswith('-')]
    full=sorted({tuple(map(int,a.split(','))) for a in args})
    if '--ledger' in sys.argv:
        out=HERE/'OpenFrontier.json'
        text=json.dumps(ledger(full),indent=1,ensure_ascii=False)+'\n'
        out.write_text(text,encoding='utf8')
        assert json.loads(out.read_text(encoding='utf8'))==json.loads(text)
        print('wrote',out.name,'full',full,ledger(full)['ClosedShards'])
    else:
        print(json.dumps(reconstruct(full),indent=2))
