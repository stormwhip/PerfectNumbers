"""Joint fixed-vector screen at the distinct live 3-adic heights 162, 166 and 168."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1Top180 import project,load


def run():
    assert __debug__
    carrier=load('H1FractionalCarrierReceipt.json'); assert carrier['scope']==[18,1]
    heights=(162,166,168); assert all(e in carrier['survivors'] for e in heights)
    results=[project(e) for e in heights]
    assert [r['scope'] for r in results]==[[18,1,e] for e in heights] and [r['prior'] for r in results]==[1291,964,993]
    return dict(scope=[18,1],heights=results,prior=sum(r['prior'] for r in results),remaining=sum(len(r['remaining']) for r in results))


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Top168Receipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
