"""Run the independently checked Round 2 evidence without writing the ledger."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def run(script, *args):
    output = subprocess.run([sys.executable, '-I', '-S', '-B', str(script), *map(str, args)],
                            cwd=ROOT, capture_output=True, text=True)
    if output.returncode:
        raise RuntimeError(f'{script.name}: {output.stderr.strip() or output.stdout.strip()}')
    return json.loads(output.stdout)


def replay(*, with_baseline=False):
    audit = run(HERE/'Audit8543.py')
    if not (audit['was_open'] and audit['excluded'] and len(audit['remaining_heights']) == 11):
        raise ValueError('unexpected (19,30) closure scope')
    seven = run(HERE/'Leverage7Replay.py', '--certificate', HERE/'Leverage7FullCertificate.json')
    frozen = json.loads((HERE/'Leverage7FullReceipt.json').read_bytes())
    if seven != frozen:
        raise ValueError('root-seven full replay differs from frozen receipt')
    extras = []
    for first in (20, 32, 34):
        stem = f'Batch7ScalingF{first}'
        checked = run(HERE/'Batch7ScalingReplay.py', HERE/(stem+'.json'))
        expected = json.loads((HERE/(stem+'Receipt.json')).read_bytes())
        if checked != expected or checked['new_complete'] != [first]:
            raise ValueError(f'root-seven first {first} differs from frozen receipt')
        extras.append(checked)
    history_dir = ROOT/'Research'/'Dec04Frontier2400'/'Root724'
    historical = run(history_dir/'Union.py') if with_baseline else json.loads(
        (history_dir/'UnionReceipt.json').read_bytes())
    remaining = set(historical['remaining'])
    old = set(historical['complete'])
    new_firsts = {seven['scope'][2], *(r['first'] for r in extras)}
    if len(new_firsts) != 4 or not new_firsts <= remaining or remaining & old or remaining | old != set(historical['domain']):
        raise ValueError('first-fiber union is not a disjoint closure within the recorded full domain')
    repeated = {'domain': historical['domain'], 'new_first_fibres': sorted(new_firsts),
                'old_complete': len(old), 'new_complete': len(old | new_firsts),
                'remaining': sorted(remaining-new_firsts), 'cold_historical_union': with_baseline}
    cross = run(HERE/'CrossVerify.py', *(['--with-baseline'] if with_baseline else []))
    x2 = run(HERE/'X2Nested.py', '--check')
    x2_parent = run(ROOT/'Research'/'P19I00009'/'Continuation'/'A'/'H6Parent.py', 2, 2)
    source = json.loads((HERE/'X2Receipt.json').read_bytes())  # already cold-checked by X2Nested
    fixed = {int(q): h for q, h in source['fixed_rows']}
    if (x2_parent['scope'] != source['scope'][:5] or x2_parent['bans'] != x2['bans']
            or not set(map(tuple, x2_parent['rows'])) <= set(fixed.items())):
        raise ValueError('wrong x2 certified parent or bans')
    if (x2['scope'] != source['scope'] or x2['whole_height_closed'] or len(x2['excluded']) != 16
            or len(x2['remaining']) != 9 or any(source['orders'][d]['remaining_with_inherited_bans']
                                               for d in ('83', '157'))):
        raise ValueError('unexpected x2 pending scope')
    payload = {'p19_h40': audit, 'p19_x2_height2': x2, 'p7_f66': seven, 'p7_additional': extras,
               'p7_first_fiber_union': repeated, 'edge47': cross}
    payload['whole_keys_closed'] = 0
    payload['whole_shards_closed'] = 0
    payload['proof_ledger_changed'] = False
    return payload


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--with-baseline', action='store_true', help='cold replay Edge47 mainline predecessor too')
    args = p.parse_args()
    print(json.dumps(replay(with_baseline=args.with_baseline), indent=2))
