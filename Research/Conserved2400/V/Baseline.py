"""Independent PR19 baseline reconstruction from pinned Git blobs; no project imports.
Stdlib only. Output is the canonical relation in both directions, not a new closure.
"""
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

PIN = '144dad248cf17788bc013cd6beff6b123790b1ba'
ROOT = Path(__file__).resolve().parents[3]
OLD = 'Research/Root19x358/OpenFrontier.json'
NEW = 'Research/JointFrontier2400/OpenFrontier.json'
MATRIX = 'Research/JointFrontier2400/Shared/Frontier.json'
CENSUS = 'Research/FermatRootValuation/Results.csv'

def blob(path):
    return subprocess.check_output(['git', 'cat-file', 'blob', PIN+':'+path], cwd=ROOT)

def relation(items):
    items = list(items)
    assert len(items) == len(set(items)), 'duplicate relation edge'
    return set(items)

def check(ledger):
    assert all(ledger['KeyToShards'].values()) and all(ledger['ShardRemainders'].values())
    fk = relation((s, tuple(map(int, k.split(',')))) for k, ss in ledger['KeyToShards'].items() for s in ss)
    fs = relation((s, tuple(k)) for s, ks in ledger['ShardRemainders'].items() for k in ks)
    assert fk == fs
    return fs

def main():
    census_rows = list(csv.DictReader(io.StringIO(blob(CENSUS).decode('utf-8-sig'))))
    owner = {r['shard']:int(r['p']) for r in census_rows}
    assert len(owner) == len(census_rows) == 3072
    m = json.loads(blob(MATRIX))['rows']
    before = relation((s,tuple(r['key'])) for r in m for s in r['shards'])
    assert len({tuple(r['key']) for r in m}) == len(m) == 47
    assert before == check(json.loads(blob(OLD))) and len(before) == 51
    gone = {(s,k) for s,k in before if k == (19,432)}
    assert gone == {('P19_I00082',(19,432))}
    edges = before - gone
    ledger = json.loads(blob(NEW))
    assert edges == check(ledger)
    ss, kk = defaultdict(list), defaultdict(list)
    for s,(p,e) in sorted(edges):
        assert owner[s] == p
        ss[s].append([p,e]); kk[f'{p},{e}'].append(s)
    counts = [len(owner)-len(ss), len(ss), len(kk),sum(len(ks)==1 for ks in ss.values()),len(edges)]
    assert counts == [3035,37,46,29,50]
    assert counts[:4] == [ledger[k] for k in ['ClosedShards','OpenShards','DistinctKeys','SingletonShards']]
    byroot = {}
    for p,n in sorted(Counter(owner.values()).items()):
        ns = sum(owner[s]==p for s in ss)
        byroot[str(p)] = dict(Closed=n-ns,Open=ns,Keys=sorted({e for _,(q,e) in edges if q==p}))
    assert byroot == ledger['ByRoot']
    return dict(commit=PIN,closed_open_keys_singleton_links=counts,by_root=byroot,shard_to_keys=ss,key_to_shards=kk,source_sha256={p:hashlib.sha256(blob(p)).hexdigest() for p in [OLD,NEW,MATRIX,CENSUS]})

if __name__ == '__main__':
    if not __debug__: raise SystemExit('assertions required')
    print(json.dumps(main(), indent=2, sort_keys=True))
