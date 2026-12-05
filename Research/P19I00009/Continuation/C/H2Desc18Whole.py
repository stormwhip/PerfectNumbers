"""Cold whole exact h2 primary exponent 18 via its mandatory 84-digit descendant."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D,Multi,H18Linear as L
from Scope import T,S
from H18Carrier import scan_carrier


def terminal(k,r,kn,ts,s):
    q=D.Q[18];triple=(T,S,q);four=(*ts,q)
    a=Multi.mixed(2,r,kn,banned=s['absent_bases'],receivers=triple)
    assert a['scope']==k and {'other','exterior_named'}<=set(a['strict_roles'])
    # These are structural role exclusions, so the same roles stay open
    # for examination independently with a larger exact receiving set.
    b=L.examine(k,r,kn,four,s);assert b['scope']==k and tuple(b['targets'])==four and b['closed_interior']
    c=scan_carrier(k,r,kn,four,s,details=True);assert c['scope']==k and tuple(c['targets'])==four and c['role']=='exterior_unnamed_linear_euler'
    assert c['closed_exterior'] and len(c['sources'])==3 and all(t['closed'] for t in c['sources'])
    x=c['sources'][1]['scan'];assert x['index']==19 and not any(x[f] for f in ('guarded','hit_guard','divisors','oversize','wide'))
    return dict(scope=k,triple=a,linear=b,carrier=c,closed=True)


def run():
    assert __debug__
    z=json.loads(json.dumps(D.run(18)));assert z==json.loads((HERE/'H2Desc18Receipt.json').read_bytes())
    assert z['scope']==[18,2,206803,18] and z['owner']==D.Q[18] and z['axis']==[2,4] and z['tail']==11 and z['remaining']==[2] and z['exact_heights_excluded']==[4]
    t=D.run(18,heights=(2,),inspect=terminal);assert t['closed'] and t['scope']==z['scope']+[z['owner'],2]
    return dict(scope=z['scope'],owner=z['owner'],axis=z['axis'],tail=z['tail'],exact_heights_excluded=z['axis'],terminal=t,remaining=[],closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H2Desc18WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
