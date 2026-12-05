"""Cold standard g12 forest proof plus independent arithmetic terminals."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from EighteenTwelveArithmetic import replay as arithmetic
from AutoAbsence import verify,require


def replay(path):
    a=arithmetic(); d=verify(path); proof=d['proof']; p=proof['pivot']; z=a['pivot']
    require(d['key']==[7,24] and d['first']==18 and '12' in proof['cases'],'not g12')
    branch=proof['cases']['12']; require(branch['pivot']==z and branch['domain']==a['domain'] and branch['tail']==a['bare_tail'],'bad g12 domain')
    for h in a['closed']:
        require(h not in branch['cases'] and int(h) in branch['missing'],'unexpected arithmetic terminal')
        branch['cases'][h]={'strict_arithmetic':True}
        branch['missing'].remove(int(h)); branch['absence_closed'].append(int(h))
        d['absence_paths'].append([(p,12),(z,int(h))])
    d['open_paths']=[path for path in d['open_paths'] if not (len(path)==2 and tuple(path[0])==(p,12) and path[1][0]==z and str(path[1][1]) in a['closed'])]
    d['g12_complete']=not any(path and tuple(path[0])==(p,12) for path in d['open_paths'])
    d['new_complete']=[18] if not d['open_paths'] else []
    return d

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('packet',type=Path);a=p.parse_args()
    print(json.dumps(replay(a.packet),indent=2))
