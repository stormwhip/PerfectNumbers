"""Compose standard conditional g16 forests with checked local 3/5 contradiction."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round7'))
from AutoAbsence import C,Q,PrimeRegistry,derive_absences,child_domain,sigma,require,verify

Z=41142795091891
ROOT=[(7,24),(Q,18)]


def replay(path):
    require(__debug__,'do not use -O')
    src=json.loads(Path(path).read_bytes()); result=verify(path)
    require(result['key']==[7,24] and result['first']==18,'not f18')
    proof=result['proof']; p=proof['pivot']
    require(PrimeRegistry({str(p):src['ecpp'][str(p)]})(p) and sigma(Q,18)%p==0,'bad second pivot')
    exact,tail=child_domain(ROOT,(19,),p)
    require('16' in exact and '16' in proof['cases'],'missing g16 conditional packet')
    branch=proof['cases']['16']; require(branch['pivot']==Z and C.pc.prime64(Z) and sigma(p,16)%Z==0,'bad g16 pivot')
    rows=exact['16']; children,end=child_domain(rows,(19,),Z)
    require(branch['domain']==list(map(int,children)) and branch['tail']==end,'incorrect third domain')
    closed=[]
    for h,child in children.items():
        if set(derive_absences(child))=={3,5}:
            require(h not in branch['cases'],'redundant forest on arithmetic terminal')
            branch['cases'][h]={'strict_arithmetic':True}; closed.append(int(h))
    branch['missing']=[h for h in branch['missing'] if h not in closed]
    branch['absence_closed']=sorted(set(branch['absence_closed'])|set(closed))
    result['absence_paths'].extend(children[str(h)][2:] for h in closed)
    result['open_paths']=[route for route in result['open_paths']
                         if not (len(route)==2 and tuple(route[0])==(p,16) and tuple(route[1])[0]==Z and route[1][1] in closed)]
    result['new_complete']=[18] if not result['open_paths'] else []
    result['g16_complete']=not branch['missing'] and all(len(route)<2 or tuple(route[0])!=(p,16) for route in result['open_paths'])
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('packet',type=Path);a=p.parse_args()
    print(json.dumps(replay(a.packet),indent=2))
