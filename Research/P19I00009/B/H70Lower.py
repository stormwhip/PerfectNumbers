"""Disjoint authenticated splits under h70 exact primary owner v=12 or v=10."""
from fractions import Fraction
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from Emitter78 import HINTS
from H70 import EXTRA
from H70Even import evaluate

SPLIT={12:25745632823,10:17970716453}
HERE=Path(__file__).resolve().parent


def profile(v):
    reg=registry();O.owner_registry=lambda:reg
    rows={**seed(70),BASE[1]:v}
    p=SPLIT[v];X,out,D=E.state(rows)
    assert reg(p) and D%p==0
    es=E.split(rows,p)
    data={}
    hints=set(O.primes(3000))|set(HINTS)|set(EXTRA)
    for e in es:
        child={**rows,p:e}
        x,o,d=E.state(child)
        primes=sorted(s for s in hints if R.C.valuation(d,s)%2)
        assert all(reg(s) for s in primes)
        eu=1 if any(a%2 for a in child.values()) else max([1,*[q for q in primes if q%4==1]])
        mass=Fraction(x*d*prod(primes),eu)
        data[e]=mass>R.B
    return es,data


def check(v,e):
    es,first=profile(v)
    assert e in es
    if first[e]:return {'height':v,'child':e,'closed':True,'by':'odd'}
    z,_=evaluate(v,exact=(SPLIT[v],e))
    return {'height':v,'child':e,'closed':z['closed'],'by':'price','details':z}


def replay(path):
    d=json.loads(path.read_bytes());out={}
    for v in (12,10):
        es,o=profile(v)
        z=d[str(v)];assert z['owner']==SPLIT[v] and z['spectrum']==es
        marks=z['closed'];assert sorted(set(marks))==marks and set(marks)<=set(es)
        for e in marks:
            value=check(v,e);assert value['closed'];print(json.dumps(value),flush=True)
        assert all(e in marks for e in es if o[e])
        out[v]={'owner':SPLIT[v],'open':sorted(set(es)-set(marks))}
    return out


if __name__=='__main__':
    assert __debug__
    args=sys.argv[1:]
    if args==['--replay']:
        print(json.dumps(replay(HERE/'Packets/H70Lower.json')),flush=True)
    elif len(args)==2:
        print(json.dumps(check(*map(int,args))),flush=True)
    else:
        for v in (12,10):print(json.dumps({'height':v,'spectrum':profile(v)}),flush=True)
