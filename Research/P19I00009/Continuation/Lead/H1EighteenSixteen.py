"""Strict exact weighted return bound on the actual fixed-Euler leaf (v3,v5)=(18,16)."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H1GenericVectors import run
from H1ScaledPositive import weighted


def check():
    assert __debug__
    z=run(2401,[16],height=18,stronger=weighted(1048576))
    assert z['scope']==[18,1,18] and z['tail']==1370 and len(z['axis'])==174
    t,=z['results'];assert t['v5']==16 and t['closed'] and t['lower_floor']==2421
    return dict(scope=[18,1,3,18,5,16],closed=True,cutoff=2401,five_scale=1048576,result=t)


if __name__=='__main__':print(json.dumps(check()))
