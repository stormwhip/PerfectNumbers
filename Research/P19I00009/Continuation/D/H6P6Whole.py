"""Cold completion of one h6 primary refine: v_P=6, not whole (18,6)."""
import argparse,json,sys
from pathlib import Path
from subprocess import run
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowPacket import P,Q,child

PARENT=[18,6,P,6]
KEY=PARENT+[Q,2]


def other():
    # Recompute both remaining named/nonlinear alternatives with the frozen
    # baseline hints, independently of the tightened anonymous linear price.
    s='''import sys,json
sys.path.insert(0,sys.argv[1]);from H6Nested import P,Q,Axis,Multi,Scope,init,prime,hints_for,scope,T,S
init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
r=Multi.mixed(6,scope(6)|{P:6,Q:2},hints_for(6),lim=100,receivers=(T,S,Q))
print(json.dumps(r,sort_keys=True))'''
    return json.loads(run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0','-c',s,str(HERE)],check=True,text=True,stdout=-1).stdout)


def check():
    assert __debug__
    n=child('H6Nested.py','6','--check-high')
    assert n['scope']==PARENT and n['owner']==Q and n['axis']==[1,2,4,5,6,8] and n['tail']==17
    assert n['cuts']==[4,5,6,8] and n['remaining']==[1,2]
    q1=child('H6FixedEuler.py','--check')
    assert q1['scope']==PARENT+[Q,1] and q1['closed'] and q1['floor']==2529
    q2=other();assert q2['scope']==KEY and {'other','exterior_named'}<=set(q2['strict_roles'])
    assert q2['counts']['exterior_named']==0 and q2['other_floor']==2461
    i=child('H6InteriorDirect.py');assert i['scope']==KEY and i['role']=='interior_unnamed_linear_euler' and i['closed_interior']
    assert i==json.loads((HERE/'H6InteriorDirectReceipt.json').read_bytes())
    e=child('H6SquareRoles.py','exterior','--check-sources')
    assert e['scope']==KEY and e['role']=='exterior' and not e['closed']
    assert [s['source'] for s in e['sources']]==[0,2] and all(s['closed'] for s in e['sources'])
    x=child('H6ExteriorScout.py','check')
    assert x['scope']==KEY and x['role']=='Phi_19_of_T_exterior_emitter' and x['closed_exterior']
    assert x==json.loads((HERE/'H6ExteriorReceipt.json').read_bytes())
    return dict(key=[19,30],scope=PARENT,kind='excluded_exact_refinement',owner=Q,
                strict_naked_tail=17,axis=n['axis'],remaining=[],whole_second_cells_closed=[],
                square=dict(scope=KEY,roles=['other','exterior_named','interior','exterior_unnamed'],
                            other_floor=q2['other_floor'],interior_bands=i['certified'],
                            exterior_carrier_bands=x['verified']))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=check()
    if a.check:assert z==json.loads((HERE/'H6P6WholeReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
