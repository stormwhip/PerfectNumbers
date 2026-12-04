"""Cold whole h10 P4/K2 mandatory third-owner partition."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10FourThird import low,P,K,test


def check():
    assert __debug__;r,z,a,h=low(2);assert a['spectrum']==[2,4] and a['first_unaffordable']==11
    b={}
    for e in (2,4):
        v=test(r,z,e,h,(P,K));assert v['closed'];b[e]=v['floor']
        if e==2:assert len(v['carriers'])==1 and v['carriers'][0]['stats']['crt']==6748
        print(json.dumps(dict(scope=[12,10,P,4,K,2,z,e],**v)),flush=True)
    assert b=={2:2646,4:3250}
    return dict(scope=[12,10,P,4,K,2],split=a,bank=b,carrier_crt=6748,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
