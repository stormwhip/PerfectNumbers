"""Replay the normative complement, then bind independently checked h6 continuation packets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent


def cold(script, *args):
    return json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                                              str(script),*map(str,args)]))


def bind_frontier(frontier_path, f, z, workers):
    assert __debug__
    assert z['status'] == 'OPEN' and z['key'] == f['key'] == [19,30]
    assert z['cells'] == f['cells'] == [[12,6]] and z['rows'] == len(f['rows']) == 127
    bank = sorted(tuple(r['scope']) for r in f['rows'])
    assert len(set(bank)) == 127 and all(s[2] == 854308671269 for s in bank)
    picks = [lambda s:s[3]==1 and s[5]!=4, lambda s:s[3]==1 and s[5]==4,lambda s:s[3]==2]
    assert all(sum(p(s) for p in picks)==1 for s in bank)
    assert [sum(p(s) for s in bank) for p in picks] == [67,27,33]
    def bind(item):
        directory, pred = item
        out = cold(HERE/directory/'Replay.py')
        assert sorted(map(tuple,out['initial'])) == [s for s in bank if pred(s)]
        rem = sorted(map(tuple,out['remaining']))
        assert all(any(t[:len(s)]==s for s in bank if pred(s)) for t in rem)
        assert len(rem) == len(set(rem)) and all(a != b[:len(a)] for a,b in zip(rem,rem[1:]))
        return dict(cohort=directory, initial=len(out['initial']), remaining=rem)
    groups = ('H6MainOneOther','H6MainOneFour','H6MainTwo')
    with ThreadPoolExecutor(max_workers=min(3,workers)) as pool:
        results = list(pool.map(bind, zip(groups,picks)))
    remaining = sorted(t for x in results for t in x['remaining'])
    return dict(base=f['base'],key=f['key'],shard=f['shard'],bound=f['bound'],complete=not remaining,
                remaining=remaining,frontier_sha256=sha256(frontier_path.read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
                cohorts=results)


def replay(workers):
    frontier_path = HERE/'Frontier.json'
    f = json.loads(frontier_path.read_bytes())
    z = cold(HERE/'Replay.py','--check','--frontier',frontier_path,'--workers',workers)
    return bind_frontier(frontier_path, f, z, workers)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',type=int,default=8,choices=range(1,9))
    p.add_argument('--cold-archive',action='store_true',help='also replay the inherited published continuation')
    args = p.parse_args()
    start = perf_counter()
    if args.cold_archive:
        argv = [sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                str(HERE.parent/'Continuation/Verify.py'),'--cold-archive','--check','--workers',str(min(6,args.workers))]
        subprocess.run(argv,check=True,stdout=sys.stderr)
    result = replay(args.workers)
    print(f'Whole-key replay: {perf_counter()-start:.3f}s',file=sys.stderr)
    print(json.dumps(result,sort_keys=True))
