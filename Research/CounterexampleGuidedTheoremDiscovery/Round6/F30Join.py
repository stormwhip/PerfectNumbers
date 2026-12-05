"""Stdlib-only cold join for the canonical (7,24) f30 fibre."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R3,R4,R5=(HERE.parent/f'Round{i}' for i in (3,4,5))
sys.path.insert(0,str(R4))
from JoinSeven import arithmetic_receipt,coverage,invoke


def replay():
    packets=[R4/'CompulsoryF30.json',R5/'FocusedF30.json',R5/'NestedF30.json',
             *(HERE/f'F30{k}.json' for k in ('Lower','Narrow','Upper'))]
    result=[invoke(R3/'SevenReplay.py',p) for p in packets]
    a=invoke(R5/'ReturnThirtySix.py','--thirty')
    if a['first']!=30 or {p['first'] for p in result}!={30}:
        raise ValueError('foreign first in f30 join')
    result.append(arithmetic_receipt(30,a['pivot'],a['domain'],a['tail'],a['closed'],a['open'],'f30-abundance'))
    f=coverage(result)[30]
    return {'key':[7,24],'bound_exponent':2400,'forbidden':[19],'first':30,
            'pivot':a['pivot'],'domain':a['domain'],'tail':a['tail'],**f,
            'new_complete':[30] if f['whole_first'] else [],'key_closed':False,'shards_claimed':0}


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
