"""Launch CGTD from an independently cold historical domain, with no seed packets supplied by the caller."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from AutoAnchor import baseline, compose, frontier, invoke


def dump(path, data):
    path.write_bytes((json.dumps(data, indent=2, sort_keys=True) + '\n').encode('utf-8'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(['git', *args], cwd=HERE, check=True, capture_output=True).stdout


def freeze_sources():
    root = Path(git('rev-parse', '--show-toplevel').decode().strip()).resolve()
    relevant = {HERE / n for n in ('AutoRun.py','AutoAnchor.py','AutoSearch.py','AutoAbsence.py')}
    commit = git('rev-parse','HEAD').decode().strip()
    sources = {}
    for path in sorted(relevant):
        name = path.relative_to(root).as_posix()
        raw = path.read_bytes()
        # Python is explicitly LF in this subtree, allowing byte-identical input checks.
        if raw != git('-C', str(root), 'cat-file', 'blob', f'{commit}:{name}'):
            raise ValueError(f'autonomous input differs from committed source: {name}')
        sources[name] = sha256(raw).hexdigest()
    if git('status','--porcelain','--untracked-files=no'):
        raise ValueError('tracked workspace changes are incompatible with an audited run')
    return commit, sources


def run(out, nodes, seconds, passes, max_depth):
    if out.exists():
        raise ValueError('run directory must not exist; preexisting packets are not allowed')
    if out == HERE.parents[2] or HERE.parents[2] in out.parents:
        raise ValueError('run directory must be outside the repository')
    commit, sources = freeze_sources()
    out.mkdir(parents=True)
    src = HERE / 'AutoSearch.py'
    if not src.is_file():
        raise ValueError('autonomous search producer is not installed')
    anchor = baseline()
    start = out / 'Frontier.json'
    dump(start, frontier(anchor))
    opts = ['--nodes', str(nodes), '--seconds', str(seconds), '--passes', str(passes), '--max-depth', str(max_depth)]
    verifier = HERE / 'AutoAbsence.py'
    if not verifier.is_file():
        raise ValueError('independent verifier is not installed')
    scratch = out / 'Artifacts'
    inputs = {'commit': commit, 'anchor_sha256': digest(start), 'source_sha256': sources,
              'policy': 'cold inherited union only; no caller-supplied hints or proofs', 'arguments': opts}
    dump(out / 'Inputs.json', inputs)
    cmd = [sys.executable, '-B', str(src), str(start), '--out', str(scratch), *opts]
    with (out / 'Search.log').open('wb') as log:
        subprocess.run(cmd, cwd=out, stdout=log, stderr=subprocess.STDOUT, check=True)
    # The scheduler owns creation of this roster; the checker never accepts a pre-existing run dir.
    if digest(start) != inputs['anchor_sha256'] or freeze_sources() != (commit, sources):
        raise ValueError('frozen input modified during run')
    report = scratch / 'AutoSearchReport.json'
    record = json.loads(report.read_bytes())
    if record['input_sha256'] != inputs['anchor_sha256'] or any(record['discovery'][k]
            for k in ('historical_books', 'historical_forests')):
        raise ValueError('producer did not consume the frozen no-seed frontier')
    roster = json.loads((scratch / 'Packets.json').read_bytes())
    if type(roster) is not list or any(type(x) is not str or Path(x).name != x or not x.endswith('.json') for x in roster):
        raise ValueError('malformed producer packet roster')
    if roster != [x['packet'] for x in record['packets'] if x['verified']]:
        raise ValueError('roster differs from producer log')
    packets = [scratch / name for name in roster]
    if any(p.is_symlink() or not p.is_file() for p in packets) or len(set(packets)) != len(packets):
        raise ValueError('unsafe or duplicated packet')
    receipts = [invoke(verifier, p) for p in packets]
    coverage = compose(anchor, receipts)
    result = {**coverage, 'provenance': inputs, 'producer_log_sha256': digest(report),
              'packets': {p.name: digest(p) for p in packets}}
    dump(out / 'RunReceipt.json', result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--nodes', type=int, default=8)
    parser.add_argument('--seconds', type=int, default=8)
    parser.add_argument('--passes', type=int, default=1)
    parser.add_argument('--max-depth', type=int, default=3)
    args = parser.parse_args()
    if min(args.nodes, args.seconds, args.passes, args.max_depth) <= 0:
        parser.error('all budget parameters must be positive')
    result = run(args.out.resolve(), args.nodes, args.seconds, args.passes, args.max_depth)
    print(json.dumps({k:result[k] for k in ('historical_complete', 'generated_complete', 'remaining',
                                           'canonical_key_proved', 'shards_claimed', 'packets')}, indent=2))


if __name__ == '__main__':
    main()
