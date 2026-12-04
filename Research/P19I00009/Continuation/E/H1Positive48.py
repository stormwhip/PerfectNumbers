"""Authenticate additional σ(5^e) factors on the surviving v3=48 leaves."""
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1Positive66 as E

FACTORS={6:(19531,),10:(12207031,),12:(305175781,),16:(409,466344409),22:(8971,332207361361),
         30:(1861,625552508473588471),36:(149,8737481256739,13971969971),
         40:(2238236249,5079304643216687969),42:(1644512641,172827552198815888791),
         46:(177635683940025046467781066894531,),48:(19531,227376585863531112677002031251,),
         52:(5960555749,17154094481,27145365052629449),58:(21180247636732981,2047572230657338751575051),
         60:(918585913061,140194179307171898833699259,8419)}


def run(cold_parent=False):
    assert __debug__
    base,_=json.loads((HERE/'H1Positive4852Receipt.json').read_bytes())
    if cold_parent:
        assert base==E.run(48)
    assert base['scope']==[18,1,48]
    labels=[x['v5'] for x in base['results'] if not x['closed']]
    assert labels==[6,10,12,16,22,30,36,40,42,46,48,52,58,60]
    assert set(FACTORS)==set(labels)
    for e,ps in FACTORS.items():
        s=E.P.R.C.sigma(5,e)
        assert E.prod(ps)==s and all(E.prime(p) for p in ps)
    z=E.run(48,labels,extra_by_e=FACTORS)
    return z


if __name__=='__main__':
    z=run(cold_parent='--cold-parent' in sys.argv)
    if '--check' in sys.argv:
        assert z==json.loads((HERE/'H1Positive48Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
