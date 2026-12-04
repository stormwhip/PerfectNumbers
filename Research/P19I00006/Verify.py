"""Reconcile all first-fiber statuses; verify new packets in isolated processes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

H = Path(__file__).resolve().parent
D0 = [1,2,4,5,6,8,9,10,12,13,16,17,18,20,22,24,25,26,28,30,33,36,37,38,40,42]
HIST = [14,21,29,32,34,41,44,45,46,48,49,50]


def run(path, *args):
    cmd = [sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/path),*map(str,args)]
    job = subprocess.run(cmd, stdout=subprocess.PIPE, check=True)
    rows = [json.loads(line) for line in job.stdout.splitlines()]
    print(json.dumps({'replayed': path, 'args': args, 'results': rows}), flush=True)
    return rows


def main():
    assert __debug__
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--skip-baseline', action='store_true', help='only for iterating over new certificates')
    p.add_argument('--partials', action='store_true', help='also cold-check known proper subdomains')
    opt = p.parse_args()
    if not opt.skip_baseline:
        baseline, = run('ReplayBaseline.py')
        assert baseline['key']==[19,18] and baseline['shard']=='P19_I00006'
        assert baseline['shard_remaining']==[[19,18]] and baseline['strict_tail']==104
        assert baseline['open']==D0 and sorted(map(int,baseline['historical']))==HIST
        assert sorted(D0+HIST)==baseline['domain']
    manifest = json.loads((H/'Frontier.json').read_bytes())
    assert manifest['historical_covered']==HIST and manifest['initial_open']==D0
    closed = {}
    for name, info in manifest['packets'].items():
        path, fs = info['path'], info['certified_t']
        style = info.get('per_t')
        if style:
            flag = (style,) if isinstance(style, str) else ()
            results = [row for f in fs for row in run(path, *flag, f)]
        else:
            results = run(path)
        got = {x['t'] for x in results if (
            (x.get('whole_fiber') is True and (x.get('status')=='PROVED' or x.get('PROVED') is True))
            or ('whole_fiber' not in x and x.get('PROVED') is True and x.get('scope', 'whole_fiber')=='whole_fiber')
        )}
        assert got==set(fs) and not (got & closed.keys()), (name, got, fs)
        closed.update({f:name for f in got})
    open_t = sorted(set(D0)-closed.keys())
    assert set(closed)<=set(D0) and open_t == manifest['open'], open_t
    assert manifest['key']==[19,18] and manifest['shard']=='P19_I00006'
    assert manifest['key_status']==manifest['shard_status']==('OPEN' if open_t else 'PROVED')
    if opt.partials:
        for info in manifest.get('partial_packets',[]):
            assert info['t'] in open_t
            run(info['path'],*info.get('args',[]))
    print(json.dumps({'key':manifest['key'],'shard':manifest['shard'],'new_whole_fibers':sorted(closed),
                      'historical_whole_fibers':HIST, 'open':open_t}, separators=(',',':')))


if __name__=='__main__':
    main()
