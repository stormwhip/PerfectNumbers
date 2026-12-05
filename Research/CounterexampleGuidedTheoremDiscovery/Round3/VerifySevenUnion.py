"""Cold-compose the full canonical (7,24) domain and optional new forest packets."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROUND2 = HERE.parent/'Round2'
STOCK = HERE.parents[1]/'Dec04Frontier2400'/'Root724'


def invoke(script, *args):
    return json.loads(subprocess.run([sys.executable, '-I', '-S', '-B', str(script), *map(str, args)],
                                     check=True, capture_output=True).stdout)


def positive_values(values):
    if (type(values) is not list or any(type(x) is not int or x <= 0 for x in values)
            or len(values) != len(set(values))):
        raise ValueError('invalid fibre set')
    return set(values)


def compose(scope, historical, known, candidates):
    if scope != [7, 24] or historical.get('key') != scope or historical.get('pivot') != 31280679788951:
        raise ValueError('canonical key or forced first prime differs')
    domain = positive_values(historical['domain'])
    complete = positive_values(historical['complete'])
    old_remaining = positive_values(historical['remaining'])
    if complete & old_remaining or complete | old_remaining != domain:
        raise ValueError('historical partition not complete')
    new = []
    for data in [*known, *candidates]:
        if data.get('key') != scope:
            raise ValueError('wrong exact key')
        values = positive_values(data['new_complete'])
        if len(values) != 1 or not values <= domain - complete:
            raise ValueError('duplicate or out-of-domain first fibre')
        if 'first' in data and values != {data['first']}:
            raise ValueError('wrong fibre in certificate')
        complete.update(values)
        new.extend(values)
    remaining = sorted(domain - complete)
    return {'key': scope, 'bound_exponent': 2400, 'forbidden': [19],
            'first_prime': historical['pivot'], 'domain': sorted(domain),
            'complete': sorted(complete), 'new_complete_since_history': sorted(new),
            'remaining': remaining, 'canonical_key_proved': not remaining,
            'ledger_changed': False, 'shards_claimed': 0}


def verify(paths):
    historical = invoke(STOCK/'Union.py')
    r66 = invoke(ROUND2/'Leverage7Replay.py', '--certificate', ROUND2/'Leverage7FullCertificate.json')
    if (r66['scope'] != [7, 24, 66] or r66['whole_first_fibers'] != 1
            or r66['remaining_third_exponents']):
        raise ValueError('wrong archived f66 checker output')
    verifier = ROUND2/'Batch7ScalingReplay.py'
    known = [{'key': [7, 24], 'new_complete': [66]}]
    known += [invoke(verifier, ROUND2/f'Batch7ScalingF{f}.json') for f in (20, 32, 34)]
    candidates = []
    for path in paths:
        check = invoke(HERE/'SevenReplay.py', path.resolve())
        if check['open_paths'] or not check['new_complete']:
            raise ValueError(f'partial forest packet cannot contribute a completed fibre: {path.name}')
        candidates.append(check)
    return compose([7, 24], historical, known, candidates)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet', type=Path, nargs='*', help='additional full first-fibre packets')
    print(json.dumps(verify(parser.parse_args().packet), indent=2))
