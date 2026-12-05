"""Cold exact replay of new (13,4) exclusions; exact residuals, never ledger updates."""
import argparse
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
ROOT = R / 'Dec04Frontier2400' / 'Root1304'
F = ROOT / 'F150'


def replay(packet, cold=True):
    if not __debug__:
        raise ValueError('run without -O')
    sys.set_int_max_str_digits(0)
    M = runpy.run_path(str(F / 'MidChildren' / 'Check.py'))
    L = M['L']
    C, B, dom, bound, Reg, load, req = (L[k] for k in ('C', 'B', 'child_domain', 'exact_absence_bound', 'PrimeRegistry', 'load', 'req'))
    P = L['F']['BASE']
    base = json.loads((ROOT / 'Receipt.jsonl').read_bytes().splitlines()[-1])
    domain, tail = P['domain'](30941)
    history, _ = P['history'](domain)
    covered = set(base['new_closed']) | history
    req(len(covered) == 71 and sorted(set(domain) - covered) == base['open'] and not history.intersection(base['new_closed']), 'wrong first-domain complement')
    if cold:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            saved = sys.argv
            try:
                sys.argv = [str(ROOT / 'Replay.py')]
                P['main']()
            finally:
                sys.argv = saved
        req(json.loads(out.getvalue().splitlines()[-1]) == base, 'prior first-fiber replay changed')
    bad = L['BAD']
    ledger, _ = load(R / 'P19I00006' / 'OpenFrontier.json')
    req(ledger['ShardRemainders']['P13_I00002'] == [[13, 4]] and ledger['KeyToShards']['13,4'] == ['P13_I00002'], 'not an open singleton')
    prior = M['verify'](F / 'MidChildren' / 'Packet.json')
    req(prior == load(F / 'MidChildren' / 'Receipt.json')[0], 'prior whole second-fiber replay changed')
    low, _ = load(F / 'LowChildren' / 'Receipt.json')  # checked by MidChildren's replay
    ds, second_tail = dom(L['ROWS'], bad, 498301)
    all_rows = {f'150.{j}': ds[str(j)] for j in prior['remaining']}
    nested = {}
    for j, record in low['children'].items():
        if not record['remaining']:
            continue
        tag = f'150.{j}'
        nd, nt = dom(all_rows.pop(tag), bad, record['pivot'])
        req(nt == record['tail'] and set(nd) == set(map(str, record['domain'])), 'nested domain drift')
        nested[j] = set(record['remaining'])
        for h in nested[j]:
            all_rows[f'{tag}.{h}'] = nd[str(h)]
    all_rows.update({str(h): [(13, 4), (30941, h)] for h in base['open'] if h != 150})
    data, digest = load(packet)
    req(type(data) is dict and set(data) == {'direct', 'splits', 'ecpp'}, 'invalid packet')
    direct, splits = data['direct'], data['splits']
    req(type(direct) is dict and type(splits) is dict and not direct.keys() & splits.keys() and
        (direct.keys() | splits.keys()) <= all_rows.keys(), 'overlap or invalid case scope')
    pr = Reg(data['ecpp'])
    used = set()

    def prime(q):
        if q >= 2**64:
            used.add(q)
        return pr(q)

    def forest(rr, node):
        req(type(node) is dict and set(node) == {'roots', 'owners', 'head'}, 'invalid forest')
        rt, ed, head = (node[k] for k in ('roots','owners','head'))
        req(type(rt) is list and all(type(q) is int and q > 2 for q in rt) and type(ed) is list and
            all(type(edge) is list and len(edge) == 2 and all(type(q) is int and q > 2 for q in edge) for edge in ed)
            and type(head) is int, 'untyped forest')
        st = C.State(rr)
        req(not st.conflict and set(st.bad) == set(bad), 'not the canonical exact state')
        C.validate_forest(st, rt, ed, head, prime)
        a = C.Forest(st, rt, ed, head).lower()[0]
        req(a == bound(rr, rt, ed, head, bad, B) and a > B, 'non-strict or inconsistent forest')
        return {'floor': len(str(a))-1, 'roots': len(rt), 'owners': len(ed)}

    direct_results = {k: forest(all_rows[k], c) for k, c in sorted(direct.items())}
    split_results = {}
    closed = set(direct)
    def split(rr, node, depth=0):
        req(depth < 3 and type(node) is dict and set(node) == {'pivot', 'cases'}, 'invalid split')
        q, cs = node['pivot'], node['cases']
        st = C.State(rr)
        req(type(q) is int and q > 2 and q not in st.rows and q not in st.bad and st.D % q == 0 and prime(q), 'pivot not certified forced')
        d, t = dom(rr, bad, q)
        prepaid = C.valuation(st.D, q)
        req(st.X*st.D*q**max(0, t-1-prepaid) <= B < st.X*st.D*q**max(0, t-prepaid), 'bad strict tail')
        req(type(cs) is dict and cs.keys() <= d.keys(), 'out of domain child')
        leaves = {j: (split(d[j], c, depth+1) if type(c) is dict and 'pivot' in c else forest(d[j], c))
                  for j, c in sorted(cs.items(), key=lambda kv: int(kv[0]))}
        open_ = [int(j) for j in d if j not in leaves or leaves[j].get('remaining')]
        return {'pivot': q, 'domain': list(map(int, d)), 'tail': t, 'leaves': leaves, 'remaining': open_}

    for tag, node in sorted(splits.items()):
        result = split(all_rows[tag], node)
        if not result['remaining']:
            closed.add(tag)
        split_results[tag] = result
    req(used == pr.subjects, 'unused ECPP certificate')
    new_second = {int(k.split('.')[1]) for k in closed if k.count('.') == 1}
    for j, old in nested.items():
        left = old - {h for h in old if f'150.{j}.{h}' in closed}
        if not left:
            new_second.add(int(j))
        nested[j] = sorted(left)
    second_open = sorted(set(prior['remaining']) - new_second)
    new_first = {int(k) for k in closed if '.' not in k}
    if not second_open:
        new_first.add(150)
    req(new_first <= set(base['open']) and new_second <= set(prior['remaining']), 'duplicate credit')
    open_first = sorted(set(base['open']) - new_first)
    return {'key': [13, 4], 'shard': 'P13_I00002', 'bound': 2400, 'packet_sha256': digest,
            'first_domain': domain, 'first_tail': tail, 'prior_first_count': len(covered), 'open_first': open_first,
            'first_value': 150, 'second_axis': 498301, 'second_domain': list(map(int, ds)), 'second_tail': second_tail,
            'prior_open_second': prior['remaining'], 'new_whole_second': sorted(new_second), 'open_second': second_open,
            'open_nested': nested, 'direct': direct_results, 'splits': split_results, 'ecpp_count': len(used),
            'new_whole_first': sorted(new_first), 'whole_key_closed': not open_first,
            'shards_claimed': 0}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--packet', type=Path, default=HERE / 'RareCertificate.json')
    ap.add_argument('--emit', action='store_true', help='print computed receipt without comparing archived receipt')
    args = ap.parse_args()
    result = replay(args.packet)
    if not args.emit and result != json.loads((HERE / 'RareReceipt.json').read_bytes()):
        raise ValueError('receipt drift')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
