"""Generate the official successor ledger only after cold replay proves the whole key."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = 'Research/P19I00006/OpenFrontier.json'
BASE = 'c3e19378929d6a9ab5489eaa8a666b418d4dbfde'
PIN = '9b01908ef4a80a4fb6f24d5141a67779d87532211aaa768609b384d265bd3eda'
SHARD, KEY = 'P19_I00009', [19,30]


def incidence(shards):
    reverse = {}
    for s, keys in shards.items():
        assert keys and len(keys) == len(set(map(tuple, keys)))
        for p,e in keys:
            reverse.setdefault(f'{p},{e}', []).append(s)
    return {k: sorted(v) for k,v in reverse.items()}


def project(proof):
    assert __debug__ and proof['base'] == BASE and proof['key'] == KEY
    assert proof['complete'] is True and not proof['remaining']
    raw = subprocess.check_output(['git','show',f'{BASE}:{SOURCE}'],cwd=ROOT)
    assert sha256(raw).hexdigest() == PIN
    assert raw == (ROOT/SOURCE).read_bytes().replace(b'\r\n', b'\n')
    before = json.loads(raw)
    shards = before['ShardRemainders']
    reverse = incidence(shards)
    assert before['KeyToShards'] == reverse and shards[SHARD] == [KEY] and reverse['19,30'] == [SHARD]
    after = {s: ks for s,ks in shards.items() if s != SHARD}
    rev = incidence(after)
    assert rev == {k:v for k,v in reverse.items() if k != '19,30'}
    census = dict(TotalShards=before['TotalShards'], ClosedShards=before['TotalShards']-len(after),
                  OpenShards=len(after), DistinctKeys=len(rev), SingletonShards=sum(len(v)==1 for v in after.values()),
                  ShardKeyEdges=sum(map(len,after.values())))
    expected = (3072,3043,29,36,23,39)
    assert tuple(census.values()) == expected
    return dict(BaselineCommit=BASE, Source=SOURCE, GlobalStatus=before['GlobalStatus'], **census,
                NewFullKeys=1, NewClosedShards=1, NewKeys=[KEY], NewShards=[SHARD],
                Evidence='Research/P19I00009/Dec06/Closure.md', KeyToShards=rev, ShardRemainders=after)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--workers', type=int, default=8, choices=range(1,9))
    p.add_argument('--cold-archive', action='store_true')
    args = p.parse_args()
    result = subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                                      str(HERE/'ReplayClosed.py'),'--workers',str(args.workers),
                                      *(['--cold-archive'] if args.cold_archive else [])])
    ledger = project(json.loads(result))
    dest = HERE.parent/'OpenFrontier.json'
    if args.write:
        dest.write_text(json.dumps(ledger, indent=2, sort_keys=True)+'\n',encoding='ascii')
    else:
        assert ledger == json.loads(dest.read_bytes())
    print(json.dumps({k:ledger[k] for k in ('ClosedShards','OpenShards','DistinctKeys','SingletonShards','ShardKeyEdges')}))
