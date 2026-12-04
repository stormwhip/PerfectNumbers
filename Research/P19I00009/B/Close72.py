"""Standalone cold replay of the whole (f,h)=(12,72) cell."""
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Domain import BASE,E,O,R,seed
from H72 import spectrum
from H72V2Split import Q,prepare


def replay(file,*args):
    p=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/file),*args],
                     check=True,capture_output=True,text=True,timeout=240)
    result=json.loads(p.stdout.splitlines()[-1])
    print(json.dumps(dict(proof=file,arguments=args,result=result)),flush=True)
    return result


def combine(dest,domain,claims):
    for e in claims:
        assert e in domain and e not in dest
        dest.add(e)


def main():
    assert __debug__
    primary=set(spectrum());p=BASE[1]; parent=seed(72)
    assert O.owner_registry()(p) and R.C.valuation(E.state(parent)[2],p)==1
    history=replay('H72.py','--replay')
    assert (history['h'],history['owner'])==(72,p)
    pclosed=set();combine(pclosed,primary,history['closed'])
    for e in (8,10,12):
        z=replay(f'H72V{e}.py',*(() if e==8 else ('--check',)))
        assert z['h']==72
        if e==8:assert z['closed_prefix']==[p,e]
        else:assert z['closed'] and z['exact']==[p,e]
        combine(pclosed,primary,(e,))
    z=replay('Close72V4.py');assert (z['h'],z['primary_owner'],z['primary_closed'])==(72,p,4)
    combine(pclosed,primary,(4,))
    z=replay('H72V6Roles.py');assert z==dict(h=72,primary_height=6,closed=True)
    combine(pclosed,primary,(6,))

    fixed,_,_,affordable=prepare()
    assert fixed=={**parent,p:2} and O.owner_registry()(Q) and R.C.valuation(E.state(fixed)[2],Q)==1
    secondary=set(affordable);assert secondary==set(E.split(fixed,Q))
    sclosed=set()
    combine(sclosed,secondary,replay('H72V2Split.py')['verified'])
    for args in ((),('--middle',),('--lower',)):
        combine(sclosed,secondary,replay('H72V2High.py',*args)['new_cuts'])
    for e in (10,12):
        z=replay(f'H72V2Child{e}.py','--check')
        assert z['scope']==[12,72,2,Q,e] and z['closed']
        combine(sclosed,secondary,(e,))
    z=replay('H72V2Child14.py');assert (z['height'],z['owner'],z['closed'])==(14,Q,True)
    combine(sclosed,secondary,(14,))
    for e,filename in ((4,'Close72V2Child4.py'),(6,'H72V2Child6Roles.py'),(8,'Close72V2Child8.py')):
        z=replay(filename)
        assert (z['h'],z['primary_height'],z['secondary_height'],z['closed'])==(72,2,e,True)
        combine(sclosed,secondary,(e,))
    z=replay('H72V2Child2Roles.py')
    assert z['scope']==[12,72,2,Q,2] and not any(z[k] for k in ('named_exterior','free_exterior','interior_count'))
    assert [i for i,_,_ in z['carrier_exterior']]==[13,73]
    a=replay('H72V2Child2Phi13Lift.py');b=replay('H72V2Child2Phi73.py','--check')
    assert a['scope']==[72,2,2,13] and a['closed'] and a['counts']==[0]*22
    assert b['index']==73 and b['complete'] and b['closed'] and not b['remaining']
    combine(sclosed,secondary,(2,))
    assert sclosed==secondary, sorted(secondary-sclosed)
    combine(pclosed,primary,(2,))
    assert pclosed==primary, sorted(primary-pclosed)
    print(json.dumps(dict(f=12,h=72,closed=True,primary_owner=p,primary_spectrum=sorted(primary),
                          secondary_owner=Q,secondary_spectrum=sorted(secondary))),flush=True)

if __name__=='__main__':main()
