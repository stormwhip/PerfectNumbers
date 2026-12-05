"""Cold join the assisted canonical f36 supplements with frozen prior evidence."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R3,R4,R5,R6=(HERE.parent/f'Round{i}' for i in (3,4,5,6))
sys.path.insert(0,str(R4))
from JoinSeven import arithmetic_receipt,coverage,invoke


def replay():
    paths=[R4/'CompulsoryF36.json',R6/'F36Upper.json',HERE/'AssistThirtySixDirect.json',HERE/'AssistThirtySixLower.json']
    final=HERE/'AssistThirtySixFinal.json'
    if final.is_file():
        paths.append(final)
    results=[invoke(R3/'SevenReplay.py',p) for p in paths]
    a=invoke(R5/'ReturnThirtySix.py')
    if a['first']!=36 or {x['first'] for x in results}!={36}:
        raise ValueError('foreign first in assisted f36 join')
    results.append(arithmetic_receipt(36,a['pivot'],a['domain'],a['tail'],a['closed'],a['arithmetic_open'],'f36-return'))
    f=coverage(results)[36]
    return {'key':[7,24],'bound_exponent':2400,'forbidden':[19],'first':36,'pivot':a['pivot'],
            'domain':a['domain'],'tail':a['tail'],**f,'new_complete':[36] if f['whole_first'] else [],
            'key_closed':False,'shards_claimed':0,'assisted':True}


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
