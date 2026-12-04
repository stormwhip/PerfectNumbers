"""Replay h70 top-owner 12 / next-owner 14 with fully factored new sigma."""
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import BASE,E,O,R,registry,seed
from H70Even import evaluate
from H70Lower import SPLIT,profile

HERE=Path(__file__).resolve().parent
P=HERE/'Packets/H70Child14Primes.json'
FACTORS=(11,31,71,3301,14107,61381,32314993,1080360781,1454013403,8483215140153124484891221,
         1886345981469778670560096844892569853046140793136330220956338490673594567450451)


def run():
    reg=registry((P,));p=SPLIT[12]
    assert all(reg(q) for q in FACTORS) and len(set(FACTORS))==len(FACTORS)
    assert prod(FACTORS)==R.C.sigma(p,14)
    assert 14 in profile(12)[0]
    z,_=evaluate(12,extra=FACTORS,exact=(p,14),prime_files=(P,))
    return z


if __name__=='__main__':
    assert __debug__
    z=run();print(json.dumps(z),flush=True)
    if '--check' in sys.argv:assert z['closed']
