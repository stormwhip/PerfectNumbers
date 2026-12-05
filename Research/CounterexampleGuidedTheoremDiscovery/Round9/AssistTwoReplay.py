"""Cold adapter for partial LowTwo packets; no discovery imports."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round6'))
from LowTwo import verify


def normal(row):
    if 'pivot' not in row:
        if 'floor' in row:
            return {k:row[k] for k in ('floor','roots','owners')}
        return {'strict_arithmetic':True} if row['closed'] else None
    cases={str(h):{'strict_arithmetic':True} for h in row['absence_closed']}
    cases.update({str(h):node for h,x in row['closed_children'].items() if (node:=normal(x)) is not None})
    return {'pivot':row['pivot'],'domain':row['original_domain'],'tail':row['bare_tail'],'cases':cases}


def replay(path):
    result=verify(path)
    if result['key']!=[7,24] or result['first']!=2:
        raise ValueError('wrong exact scope')
    cases={str(g):{'strict_arithmetic':True} for g in result['inherited_closed']}
    cases.update({str(g):node for g,x in result['cases'].items() if (node:=normal(x)) is not None})
    return {'key':result['key'],'first':2,'sha256':result['sha256'],
            'new_complete':[2] if result['first_closed'] else [],
            'proof':{'pivot':result['pivot'],'domain':result['original_domain'],
                     'tail':result['bare_tail'],'cases':cases}}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet',type=Path)
    a=p.parse_args()
    print(json.dumps(replay(a.packet),indent=2))
