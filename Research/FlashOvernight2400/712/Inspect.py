"""Inspect frozen packet schemas without loading them into the model context."""
import json, gzip, sys
from pathlib import Path
N=Path(__file__).resolve()
R=N.parents[2]  # Research
NB=R/'DualKeyBreakthrough2400/A/Next712'
UE=R/'UnifiedEvening2400/B'

def shape(x,d=0):
    if isinstance(x,dict): return {k:shape(v,d+1) for k,v in list(x.items())[:3]} if d<2 else 'dict[%d]'%len(x)
    if isinstance(x,list): return ['list[%d]'%len(x)]+([shape(x[0],d+1)] if x and d<2 else [])
    if isinstance(x,str) and len(x)>40: return '<str len %d>'%len(x)
    return type(x).__name__

def short(x,d=0):
    if isinstance(x,dict):
        return {k:(short(v,d+1) if d<2 else '...') for k,v in list(x.items())} if d<2 else 'dict[%d]'%len(x)
    if isinstance(x,list): return ['[%d]'%len(x)]+([short(x[0],d+1)] if x and d<2 else [])
    return x

for name in ('Pack1.json','Pack2.json','Donors1.json','Fiber1.json','Transfer1.json','Transfer2.json','Fiber2.json','Fiber3.json'):
    d=json.loads((NB/name).read_bytes())
    print('==',name,'top',list(d))
    rows=d.get('rows',{})
    print('  rows',len(rows))
    k=next(iter(rows))
    print('  first key',k,'shape',json.dumps(short(rows[k]))[:600])
    if 'primes' in d: print('  primes',len(d['primes']),'ecpp',len(d.get('ecpp',{})))
print('== historical Seven-12 trees')
for p in sorted(UE.glob('Seven-12-*.json.gz')):
    d=json.loads(gzip.decompress(p.read_bytes()))
    print(p.name,'keys',list(d),'P',d.get('prefix'),'nroots',len(d.get('roots',[])),'nedges',len(d.get('edges',[])),'head',d.get('head'),'absent',d.get('absent'),'ecpp',len(d.get('ecpp',{})))
print('== Tail7')
for p in sorted(UE.glob('Tail7-*.json.gz')):
    d=json.loads(gzip.decompress(p.read_bytes()))
    print(p.name,'keys',list(d),'nroots',len(d.get('roots',[])),'nedges',len(d.get('edges',[])),'head',d.get('head'),'ecpp',len(d.get('ecpp',{})))
