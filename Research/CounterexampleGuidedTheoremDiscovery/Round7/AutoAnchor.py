"""Cold first-domain anchor for autonomous (7,24) runs; no assisted overlays."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'Round4'))
from JoinSeven import coverage, invoke


def baseline():
    r3 = HERE.parent/'Round3'
    raw = invoke(r3/'VerifySevenUnion.py')
    if raw['key'] != [7,24] or raw['bound_exponent'] != 2400 or raw['forbidden'] != [19]:
        raise ValueError('wrong historical anchor scope')
    if raw['canonical_key_proved'] or set(raw['complete']) & set(raw['remaining']):
        raise ValueError('baseline not an open partition')
    if sorted(raw['complete'] + raw['remaining']) != raw['domain']:
        raise ValueError('historical domain differs')
    return raw


def compose(anchor, generated):
    """Only cold-verified run outputs may populate this argument."""
    fibres = coverage(generated)
    if not fibres.keys() <= set(anchor['remaining']):
        raise ValueError('new proof claims an already covered or foreign first')
    proven = sorted(f for f, x in fibres.items() if x['whole_first'])
    remaining = sorted(set(anchor['remaining']) - set(proven))
    return {'key': [7,24], 'bound_exponent': 2400, 'forbidden': [19],
            'domain': anchor['domain'], 'historical_complete': anchor['complete'],
            'generated_complete': proven, 'remaining': remaining, 'fibres': fibres,
            'canonical_key_proved': not remaining, 'shards_claimed': 0, 'ledger_changed': False}


def frontier(anchor):
    return {**compose(anchor, []), 'fibres': {str(f): {'whole_first': False, 'open_paths': [[]]}
                                            for f in anchor['remaining']}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packets', nargs='*', type=Path)
    args = parser.parse_args()
    anchor = baseline()
    if not args.packets:
        print(json.dumps(frontier(anchor), indent=2))
        return
    verifier = HERE/'AutoAbsence.py'
    receipts = [invoke(verifier, p.resolve()) for p in args.packets]
    # This CLI classifies mathematical coverage only; it does not establish run provenance.
    print(json.dumps(compose(anchor, receipts), indent=2))


if __name__ == '__main__':
    main()
