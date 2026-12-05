"""Cold four exact upper branches under f12/h18/P2."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H18 import setup,test,P,Q,F,G

def check():
    p,s,c,a=setup();assert a['spectrum']==[2,4,6,8,10,12] and a['first_unaffordable']==25
    b={}
    for h in (6,8,10,12):
        z=test(c,Q,h,(*F,*G),(P,));assert z['closed'];b[h]=z.get('floor',z.get('why'))
        print(json.dumps(dict(scope=[12,18,P,2,Q,h],**z)),flush=True)
    assert b=={6:2787,8:3080,10:3367,12:'mandatory'}
    return dict(scope=[12,18,P,2],secondary=a,closed_heights=b,remaining=[2,4],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
