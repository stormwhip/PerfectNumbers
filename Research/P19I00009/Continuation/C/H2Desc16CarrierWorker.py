"""Fresh A namespace: each supplied coordinate gets an independent MITM cap."""
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from CarrierMITM import scan

if __name__=='__main__':
    assert __debug__
    t,k,z,u,it=json.load(sys.stdin);assert len(it)==700
    a=[dict(coordinates=v,scan=scan(t,k,z,u,{tuple(v):w},3_000_000,64,True)) for v,w in it]
    print(json.dumps(a))
