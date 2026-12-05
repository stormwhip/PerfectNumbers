"""Cold h10/P8 upper and Q4 complete nested cover, leaving Q1/Q2."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10Eight import ready,P,Q,test
from H10QNest import low
from H22 import abundant


def check():
    assert __debug__;r,s,h=ready();assert s['spectrum']==[1,2,4,5,6,8,9,10,12,13,14,16,17] and s['first_unaffordable']==35
    b={};w,z,t,hh=low(8,4);assert t['spectrum']==[2,4] and t['first_unaffordable']==10
    for j in t['spectrum']:
        x,ns=abundant({**w,z:j},hh);assert x>2;print(json.dumps(dict(scope=[12,10,P,8,Q,4,z,j],why='abundance',closed=True)),flush=True)
    b[4]='two_abundance_children'
    r,s,h=ready()
    for j in (5,6,8,9,10,12,13,14,16,17):
        v=test(r,Q,j,h,(P,));assert v['closed'];b[j]=v.get('floor',v.get('why'));print(json.dumps(dict(scope=[12,10,P,8,Q,j],**v)),flush=True)
    assert b=={4:'two_abundance_children',5:'abundance',6:2730,8:2905,9:3004,10:3067,12:3234,13:3334,14:'abundance',16:'mandatory',17:'abundance'}
    return dict(scope=[12,10,P,8],split=s,fourth=t,closed_heights=b,remaining=[1,2],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
