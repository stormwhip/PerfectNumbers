"""Cold-compose assisted additions; never reports that CGTD created them autonomously."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R3,R4,R5 = (HERE.parent/n for n in ('Round3','Round4','Round5'))
sys.path.insert(0,str(R4))
from JoinSeven import arithmetic_receipt, coverage, frozen_round4_packets, invoke, low_receipts


def evidence(workers=1):
    if type(workers) is not int or not 1 <= workers <= 8:
        raise ValueError('workers must be 1..8')
    paths = [*frozen_round4_packets(),
             *(R5/(n+'.json') for n in ('F46Upper','F46Lower','F22Packet','FocusedF18','FocusedF30','NestedF18','NestedF30')),
             *(HERE/(n+'.json') for n in ('F30Lower','F30Narrow','F30Upper','F22OtherPacket','F22OtherSplitPacket'))]
    specs = [(R3/'VerifySevenUnion.py',), *((R3/'SevenReplay.py',p) for p in paths),
             (R4/'LowSeven.py','--summary'), (HERE/'LowFourReplay.py',HERE/'LowFourPacket.json'),
             (HERE/'LowTwo.py',HERE/'LowTwoPacket.json')]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        historical, *results, low_summary, low, low2 = pool.map(lambda s: invoke(*s), specs)
    results.extend(low_receipts(low_summary))
    for name, f, open_field, opts in (('ReturnThirtySix',36,'arithmetic_open',()),
                                       ('F46Return',46,'open',()),
                                       ('ReturnThirtySix',30,'open',('--thirty',))):
        d=invoke(R5/(name+'.py'), *opts)
        if d['first'] != f:
            raise ValueError('wrong arithmetic replay first')
        results.append(arithmetic_receipt(f,d['pivot'],d['domain'],d['tail'],d['closed'],d[open_field],f'{name}:{f}'))
    if low['key'] != [7,24] or low['first'] != 4 or low['new_complete'] != [4] or low['open_paths']:
        raise ValueError('the dedicated full f4 replay did not close its scope')
    results.append(arithmetic_receipt(4,low['pivot'],low['old'],low['bare_tail'],low['closed'],low['open'],'LowFour-full:4'))
    if low2['key'] != [7,24] or low2['first'] != 2:
        raise ValueError('wrong f2 replay scope')
    results.append(arithmetic_receipt(2,low2['pivot'],low2['original_domain'],low2['bare_tail'],
                    sorted(low2['inherited_closed']+low2['new_closed']),low2['remaining'],'LowTwo:2'))
    return historical, results


def replay():
    historical, results = evidence()
    return compose_assisted(historical, results)


def compose_assisted(historical, results):
    fibres=coverage(results)
    if not fibres.keys() <= set(historical['remaining']):
        raise ValueError('overlap with historical whole-fibre baseline')
    complete=sorted(set(historical['complete']) | {f for f,d in fibres.items() if d['whole_first']})
    remaining=sorted(set(historical['domain']) - set(complete))
    return {'key':[7,24], 'bound_exponent':2400, 'forbidden':[19], 'complete':complete, 'remaining':remaining,
            'fibres':fibres, 'canonical_key_proved':not remaining, 'autonomous':False, 'shards_claimed':0,
            'ledger_changed':False}


if __name__=='__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(replay(),indent=2))
