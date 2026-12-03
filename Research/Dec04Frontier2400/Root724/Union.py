"""Cold-compose the complete first-fiber ledger for (7,24)."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def packet(path, *args):
    cmd = [sys.executable, '-I', '-S', '-B', '-X', 'int_max_str_digits=0', str(HERE / path), *args]
    return json.loads(subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout)


def compose():
    base = packet('Replay.py')
    stages = [packet('Novel/Check.py', '--compare'), packet('Residual/Check.py'), packet('Deep72/Check.py')]
    live = set(base['domain'])
    historical = set(base['historical_complete'])
    closed = set(historical)
    increments = [base['new_complete']]
    for stage in stages:
        if 'existing_complete' in stage and set(stage['existing_complete']) != closed | set(increments[0]):
            raise ValueError('scoped historical set differs')
        increments.append(stage['new_complete'])
    for new in increments:
        s = set(new)
        if len(s) != len(new) or not s <= live - closed:
            raise ValueError('duplicate or out-of-domain first fiber')
        closed |= s
    residual = sorted(live - closed)
    return {'key': base['key'], 'pivot': base['pivot'], 'domain': sorted(live),
            'historical_complete': sorted(historical), 'increments': increments,
            'complete': sorted(closed), 'remaining': residual, 'key_closed': not residual,
            'shards_claimed': 0}


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('do not use -O')
    result = compose()
    expected = json.loads((HERE / 'UnionReceipt.json').read_bytes())
    if result != expected:
        raise ValueError('cold-composed exact ledger differs')
    print(json.dumps(result, indent=2))
