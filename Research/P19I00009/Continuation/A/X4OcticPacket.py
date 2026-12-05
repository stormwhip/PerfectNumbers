"""Cold-bind the fully excluded x4 primary octic descendant, not the original."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SquarePacket import read,ROOT,R,P,Q


def run(cold):
    scope=ROOT+[R,8];a=read('X4SplitReceipt.json','Scout.py',['4'],cold);assert a['scope']==ROOT and a['owner']==R and 8 in a['open']
    b=read('X4OcticGridReceipt.json','X4OcticGrid.py',[],cold);assert b['scope']==scope and b['axes']==[P,Q]
    c=read('X4OcticTailReceipt.json','X4OcticTail.py',[],cold);assert c['scope']==scope and c['axes']==[P,Q] and c['live']==b['open'] and c['open']==[[2,2]]
    z=read('X4OcticLastReceipt.json','X4OcticLast.py',[],cold);assert z['scope']==scope+[P,2,Q,2] and z['closed']
    s=z['carrier'];assert not(s['divisors'] or s['guarded'] or s['oversize'])
    return dict(scope=scope,cold=cold,closed=True,new_original_exclusions=[],carrier_classes=s['classes'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');a=p.parse_args();print(json.dumps(run(a.cold),sort_keys=True))
