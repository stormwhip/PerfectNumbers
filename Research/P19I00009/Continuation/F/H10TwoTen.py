"""h10 P2/Q10 exact 268-digit owner closes remaining affordability classes."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,test,P,Q,F,G1,G2,E,O,R,registry,exact_split
from H22 import abundant

L=6718835574470636233116035643725377001442486357664208545642288850551042725038822625572303199234029025358748403362098422573426264576644486239675654276606212720387120105697688865365612644890771366377025316018981937386673354658102638407465191708096596346126053682757621189


def ready():
    p,a,x,b,c,s=setup();assert 10 in s['spectrum']
    d=Path(__file__).resolve().parent;rg=registry(tuple(d/n for n in ('H10Primes.json','H54NestedPrimes.json','H10TwoTenPrimes.json')));O.owner_registry=lambda:rg
    assert rg(L) and rg(23) and 23*L==R.C.sigma(Q,10)
    r={**c,Q:10};a=exact_split(r,L,E.split(r,L));return r,a,(*F,*G1,*G2,23,L)

def check():
    assert __debug__;p,s,h=ready();assert s['spectrum']==[1] and s['first_unaffordable']==4
    z=test(p,L,1,h,(P,Q));assert z['closed'] and z['floor']==2767 and z['why']=='fixed_euler'
    return dict(scope=[12,10,P,2,Q,10],split=s,bank=z,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
