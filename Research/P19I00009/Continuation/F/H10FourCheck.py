"""Cold complete h10/P4 cover across all exact mandatory exponents."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10FourUpper import check as upper
from H10FourK2 import check as square
from H10FourLower import check as fourth
from H10FourThird import low,P,K
from H10Fixed import fixed


def check():
    assert __debug__;v=upper();assert v['remaining']==[1,2,4];print(json.dumps(v),flush=True)
    r,z,s,h=low(1);assert s['spectrum']==[2,4,6,8,10] and s['first_unaffordable']==21
    euler={}
    for e in s['spectrum']:
        a=fixed({**r,z:e},h,(P,K,z));assert a['closed'];euler[e]=a.get('floor',a.get('why'));print(json.dumps(dict(scope=[12,10,P,4,K,1,z,e],**a)),flush=True)
    assert euler=={2:'abundance',4:2619,6:2960,8:'abundance',10:'mandatory'}
    k=square();assert k['closed'];print(json.dumps(k),flush=True)
    m=fourth();assert m['closed'] and [c['stats']['crt'] for c in m['carriers']]==[1548,14];print(json.dumps(m),flush=True)
    return dict(scope=[12,10,P,4],split=v['split'],upper=v['closed_heights'],euler_split=s,euler=euler,square=k['bank'],fourth_carrier_crt=[1548,14],leaves=13,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
