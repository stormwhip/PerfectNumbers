"""Capacity-only linear Euler projection; no emitter-discovery hypothesis."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LIN = HERE.parents[1] / 'ExactPricing2400' / 'LinearPilot'
sys.path.insert(0,str(HERE))
from Replay import P, S, prior


def project(Q):
    assert Q == 10**550
    full = {(i, j) for i in range(1, 269) for j in range(1, 102)}
    old_cap = 13*10**580
    old_excluded = set()
    tail = set()
    for i, j in sorted(full):
        m = P**i*S**j
        start = 2*m-1
        if start >= old_cap:
            old_excluded.add((i, j))
        elif start >= Q:
            tail.add((i, j))
    assert not old_excluded & tail
    pin = json.loads((LIN/'GridQ550.json').read_bytes())
    short = {tuple(t) for t in pin['closed']}
    assert pin['new'] == '1*10^550' and pin['old'] == '13*10^580'
    historical_wide, pins = prior()
    historical_short = {tuple(row['ij']) for row in pin['old_short'] if row['excluded']}
    assert len(short) == pin['delta'] == 901 and pin['pins']==pins
    assert len(historical_short)==68 and not ((historical_short|historical_wide)&short or historical_short&historical_wide)
    assert tail==short|historical_wide|historical_short
    return dict(strict_cap_exponent=550, positive_positions=len(full),
                older_direct=len(old_excluded), direct_new_vs_older_cap=len(tail),
                matched_historical_short_delta=len(short),
                surviving_direct_only=len(full-old_excluded-tail),
                remaining_in_historical_comparison=23881-len(short))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record', action='store_true')
    a = p.parse_args()
    out = project(10**550)
    path = HERE/'Direct550.json'
    if a.record:
        with path.open('x', encoding='ascii', newline='\n') as f:
            json.dump(out, f, indent=2, sort_keys=True)
            f.write('\n')
    else:
        assert out == json.loads(path.read_bytes())
    print(json.dumps(out, sort_keys=True))
