"""Bind the exact A^12 row under P²/R^6 using distinct Euler roles."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6R6Axis import A,KEY
from LowPacket import child


def run(e=12):
    assert __debug__ and e in (10,12);key=KEY+[A,e]
    a=child('H6R6Axis.py','--price',str(e));assert a['scope']==KEY and a['owner']==A and len(a['results'])==1
    t=a['results'][0];assert t['scope']==key and t['counts']['exterior_named']==0 and t['other_floor']=={10:2609,12:2662}[e]
    assert {'other','exterior_named'}<=set(t['strict_roles'])
    b=child('H6R6Linear.py',str(e),'--check-a12');assert b['scope']==key and b['raw_floor']=={10:2790,12:2850}[e]
    assert b['inside']['closed'] and all(u==[0,0] for u in b['exterior'])
    return dict(scope=key,closed=True,roles=dict(other_floor=t['other_floor'],named_exterior=0,anonymous_interior=True,anonymous_exterior=True))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',nargs='?',type=int,choices=(10,12),default=12);a=p.parse_args()
    print(json.dumps(run(a.e),sort_keys=True))
