"""Cold partial proof on the h42 L=1 secondary spectrum, leaving small heights."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Fixed import split,price,P


def check():
    assert __debug__
    a=split(1);sp,cheap,stay=a
    assert sp['spectrum']==list(range(2,53,2)) and sp['first_unaffordable']==106
    assert cheap=={14:'abundance',44:'abundance'}
    bank={}
    for h in stay:
        if h<=12:continue
        b=price(a,1,h);assert b['closed'];print(json.dumps(b),flush=True)
        bank[h]=b.get('floor','odd')
    rem=sorted(set(sp['spectrum'])-set(cheap)-set(bank))
    assert rem==[2,4,6,8,10,12]
    return dict(scope=[12,42,P,1],split=sp,cheap_closed=cheap,bank=bank,remaining=rem,closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check']
    print(json.dumps(check()),flush=True)
