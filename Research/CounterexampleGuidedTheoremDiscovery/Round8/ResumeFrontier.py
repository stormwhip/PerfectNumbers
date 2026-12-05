"""Derive exact remaining first/leaf priorities from a cold-audited autonomous run."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from ColdAuditRun import audit


def plan(receipt):
    if not receipt.get('trace_consistent'):
        raise ValueError('need a cold-audited run receipt')
    remaining=receipt['remaining']
    fibres={}
    for f in remaining:
        value=receipt['fibres'].get(f,receipt['fibres'].get(str(f)))
        if value is None:
            value={'whole_first':False,'open_paths':[[]]}
        if value['whole_first'] or not value['open_paths']:
            raise ValueError('remaining first declared complete')
        fibres[str(f)]=value
    return {'key':receipt['key'],'bound_exponent':receipt['bound_exponent'],'forbidden':receipt['forbidden'],
            'remaining':remaining,'fibres':fibres,'parent_commit':receipt['algorithm_source']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path)
    args=p.parse_args()
    print(json.dumps(plan(audit(args.run.resolve())),indent=2))
