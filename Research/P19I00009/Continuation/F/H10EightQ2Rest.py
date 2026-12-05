"""Cold four remaining h10/P8/Q2 tertiary branches apart from D4 and upper."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QDeep import ready,P,Q,fixed
from H10EightQ2Low import check as role


def check():
    assert __debug__;r,z,s,h=ready(8,2);assert s['spectrum']==[1,2,4,5,6,8,9,10,12,13,14] and s['first_unaffordable']==31
    euler={};ordinary={}
    for j in (1,5):
        v=fixed({**r,z:j},h,(P,Q,z));assert v['closed'];euler[j]=v['floor'];print(json.dumps(dict(scope=[12,10,P,8,Q,2,z,j],**v)),flush=True)
    for j in (2,6):
        v=role(j,'roles');assert v['closed'] and v['roles']['free']==0
        ordinary[j]=[a['stats']['crt'] for a in v['carriers']];print(json.dumps(dict(scope=[12,10,P,8,Q,2,z,j],**v)),flush=True)
    assert euler=={1:2774,5:3131} and ordinary=={2:[17114,1896],6:[]}
    return dict(scope=[12,10,P,8,Q,2],split=s,euler=euler,ordinary_carrier_crt=ordinary,remaining=[4,8,9,10,12,13,14],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
