"""Cold h32 Q2 V-axis complement and exact V1 fixed-Euler side cover."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import E,R,Q,V,U,P,QH,run,setup


def verify():
    assert __debug__
    r={**setup(),Q:2};es=E.split(r,V);assert es==QH and R.C.valuation(E.state(r)[2],V)==1
    rem=[2,6];todo=[v for v in es if v not in rem and v!=1]
    for v in todo:
        z=run(2,v=v);assert z['scope']==[12,32,Q,2,V,v] and z['closed']
        print(json.dumps(z,sort_keys=True),flush=True)
    r[V]=1;us=E.split(r,U);assert us==list(range(2,25,2)) and R.C.valuation(E.state(r)[2],U)==1
    for u in us[1:]:
        z=run(2,v=1,w=u);assert z['scope']==[12,32,Q,2,V,1,U,u] and z['closed']
        print(json.dumps(z,sort_keys=True),flush=True)
    r[U]=2;ps=E.split(r,P);assert ps==list(range(2,39,2)) and R.C.valuation(E.state(r)[2],P)==1
    for p in ps:
        z=run(2,p=p,v=1,w=2);assert z['scope']==[12,32,Q,2,P,p,V,1,U,2] and z['closed']
        if p==2:assert z['why']=='fixed_euler' and z['floor']==2401
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,32,Q,2],whole_closed=False,owner=V,spectrum=es,closed_heights=sorted([1,*todo]),remaining=rem,
                euler_owner=U,euler_owner_heights=us,euler_owner_square_primary=ps,prior_required='Part32Upper.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
