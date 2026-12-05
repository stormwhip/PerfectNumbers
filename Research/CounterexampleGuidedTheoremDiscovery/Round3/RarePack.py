"""Discovery-only: compact strict witnesses and generate offline PARI ECPP chains."""
import argparse
import json
import subprocess
import sys

from RareGrow import B, C, HERE, BAD, CHILD, exact_cases

GP = '/home/storm/opt/p19-tools/usr/bin/gp'


def compact(rr, cert):
    s = C.State(rr)
    rt, ed, head = (cert[k] for k in ('roots', 'owners', 'head'))

    def trim(roots, owners):
        live = set(roots)
        out = []
        for q, p in owners:
            if p in live:
                out.append([q, p])
                live.add(q)
        return out

    def strong(roots, owners):
        return C.Forest(s, roots, owners, head).lower()[0] > B

    for q in sorted(rt, key=lambda q: (q < 2**64, q)):
        roots = [p for p in rt if p != q]
        owners = trim(roots, ed)
        if strong(roots, owners):
            rt, ed = roots, owners
    for q, _ in reversed(ed[:]):
        owners = trim(rt, [e for e in ed if e[0] != q])
        if strong(rt, owners):
            ed = owners
    if not strong(rt, ed):
        raise ValueError('not a strict forest')
    return {'roots': rt, 'owners': ed, 'head': head}


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gp', default=GP)
    p.add_argument('--split', action='append', nargs=3, metavar=('TAG','PIVOT','STAMP'), default=[])
    args = p.parse_args()
    rows = exact_cases()
    scratch = HERE / 'RareScratch'
    data = {}
    for stamp in ('Deep', 'FirstControls'):
        data.update(json.loads((scratch / f'Rare{stamp}.json').read_bytes()))
    certs = {k: compact(rows[k], r) for k, r in data.items() if r['strict']}
    splits = {}
    for k, q, stamp in args.split:
        q = int(q)
        parent = k.rsplit('.', 1)[0]
        container, item = splits, k
        if parent in splits:
            container = splits[parent]['cases']
            item = k.rsplit('.', 1)[1]
        ds, _ = CHILD(rows[k], BAD, q)
        data = json.loads((scratch / f'Rare{stamp}.json').read_bytes())
        cases = {h: compact(rr, data[f'{k}.{h}']) for h, rr in ds.items() if data[f'{k}.{h}']['strict']}
        container[item] = {'pivot': q, 'cases': cases}
        for h, rr in ds.items():
            rows[f'{k}.{h}'] = rr
    def subjects(node):
        if 'pivot' in node:
            yield node['pivot']
            for child in node['cases'].values():
                yield from subjects(child)
        else:
            yield from node['roots']
            yield from (q for q, _ in node['owners'])
    want = {q for node in list(certs.values()) + list(splits.values()) for q in subjects(node) if q >= 2**64}
    # The inherited nested pivots are verified by the unchanged prior checker.
    data = 'default(nbthreads,1);\n' + ''.join(f'print(primecert({q}));\n' for q in sorted(want))
    result = subprocess.run(['wsl', '-d', 'Ubuntu', '--', args.gp, '-fq', '-s', '128M'], input=data,
                            text=True, capture_output=True, check=True)
    chains = [json.loads(line) for line in result.stdout.splitlines()]
    if {c[0][0] for c in chains} != want or len(chains) != len(want):
        raise ValueError(result.stderr)
    packet = {'direct': certs, 'splits': splits, 'ecpp': {str(c[0][0]): c for c in chains}}
    (HERE / 'RareCertificate.json').write_text(json.dumps(packet, indent=2) + '\n', encoding='ascii')
    print('pack', sorted(certs), {k: sorted(s['cases']) for k, s in splits.items()}, 'chains', len(chains))


if __name__ == '__main__':
    main()
