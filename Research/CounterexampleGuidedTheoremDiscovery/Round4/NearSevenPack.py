"""Pack only new exact Second/Third leaves and cold-verify the Round4 supplement."""
import argparse
import json
from pathlib import Path
from subprocess import run
import sys
from time import perf_counter

from NearSevenSearch import HERE, R3, TARGET, Q, child_domain, read, store
from SevenPack import compact
from SevenReplay import verify


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('first', type=int, choices=TARGET)
    p.add_argument('stages', nargs='+', type=Path)
    p.add_argument('--scratch', type=Path, required=True)
    p.add_argument('--seconds', type=int, default=120)
    p.add_argument('--no-compact', action='store_true', help='retain the discovery forest unchanged')
    args = p.parse_args()
    scratch = args.scratch.resolve()
    if scratch == R3 or R3 in scratch.parents:
        p.error('scratch must be isolated from Round3')
    start = perf_counter(); want = set()
    first = args.first
    r3 = read(R3 / f'SevenF{first}.json'); pivot = r3['proof']['pivot']
    ds, _ = child_domain([(7,24),(Q,first)], (19,), pivot)
    tree = {'pivot':pivot,'cases':{}}
    if pivot >= 2**64:
        want.add(pivot)

    def leaf(rows, record):
        forest = record['forest'] if args.no_compact else compact(rows, record['forest'], 48)
        want.update(q for q in forest['roots'] + [q for q,z in forest['owners']] if q >= 2**64)
        return forest

    for path in args.stages:
        n = read(path); g = str(n['second'])
        if n['first'] != first or int(g) not in TARGET[first] or g in tree['cases'] or ds[g] != [tuple(x) for x in n['rows']]:
            p.error(f'foreign or duplicate stage: {path}')
        rows = ds[g]
        if 'record' in n:
            if not n['record']['strict_hint']:
                p.error(f'non-strict discovery stage: {path}')
            tree['cases'][g] = leaf(rows,n['record'])
        else:
            q = n['pivot']; sub, tail = child_domain(rows,(19,),q)
            assert (list(map(int,sub)),tail) == (n['domain'],n['tail'])
            cases = {h:leaf(sub[h],v) for h,v in n['cases'].items() if v['strict_hint']}
            if not cases:
                p.error(f'no strict discovery stages: {path}')
            tree['cases'][g] = {'pivot':q,'cases':cases}
            if q >= 2**64:
                want.add(q)
        print(f'compacted f={first} g={g}, wall={perf_counter()-start:.2f}',flush=True)

    suffix = ''.join(f'G{g}' for g in sorted(tree['cases'], key=int))
    cachepath = scratch / f'NearSevenF{first}{suffix}ECPP.json'
    cached = read(cachepath) if cachepath.exists() else {}
    inherited = {}
    for path in sorted(R3.glob('SevenF*.json')):
        if path.stem[6:].isdigit():
            inherited.update(read(path)['ecpp'])
    for path in sorted(R3.glob('SevenECPPF*.json')):
        inherited.update(read(path))
    inherited.update(cached)
    book = {str(q):inherited[str(q)] for q in want if str(q) in inherited}
    missing = sorted(want - set(map(int,book)))
    print(f'ECPP cached={len(book)} missing={len(missing)}',flush=True)
    for i in range(0,len(missing),12):
        batch = missing[i:i+12]
        cp = run(['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M'], input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch), text=True,capture_output=True,timeout=args.seconds,check=True)
        chains = [json.loads(line) for line in cp.stdout.splitlines() if line.startswith('[')]
        assert [c[0][0] for c in chains] == batch, cp.stderr
        for c in chains:
            book[str(c[0][0])] = cached[str(c[0][0])] = c
        store(cachepath,cached)
        print(f'ECPP {i+len(batch)}/{len(missing)}, wall={perf_counter()-start:.2f}',flush=True)
    candidate = scratch / f'NearSevenF{first}{suffix}Pending.json'
    store(candidate, {'key':[7,24],'first':first,'proof':tree,'ecpp':book})
    receipt = verify(candidate)
    dest = HERE / f'NearSevenF{first}{suffix}.json'
    store(dest, read(candidate)); store(dest.with_name(f'{dest.stem}Receipt.json'), receipt)
    print(f'{dest.name}: {len(receipt["strict_leaf_paths"])} strict new leaf paths, wall={perf_counter()-start:.2f}')


if __name__ == '__main__':
    main()
