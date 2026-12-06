"""Exact compulsory-owner spectra below the five lowest unresolved 3169 heights."""
import json,subprocess,sys
from pathlib import Path
from functools import cache
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from AnchorDelta import assess,H,R,E,O,SCOPE,exact_split
from BigPrime import PrimeRegistry
BASE=SCOPE+[61,2,97,2,3169]
FACTORS={2:(3,3348577),4:(61,1653850268201),6:(71,491,8429,3447899565839),12:(53,13751549137,51206126365213,27495050288861117),16:(103,5458633,184065236096494092094574928338134239077340652559)}

def work(selected,price):
    _,_,fixed=H.K.setup(); rg=O.owner_registry(); packet=json.loads((HERE/'A22Forest.json').read_bytes()); cert=PrimeRegistry(packet['ecpp'])
    add=json.loads((HERE/'A22Low3169Primes.json').read_bytes()); reg=PrimeRegistry(add)
    @cache
    def ck(q):return rg(q) or (str(q) in packet['ecpp'] and cert(q)) or (str(q) in add and reg(q))
    O.owner_registry=lambda:ck
    zz=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==SCOPE and R.C.sigma(47,2)%61==R.C.sigma(61,2)%97==R.C.sigma(97,2)%3169==0
    out=[]
    for e in selected:
        s=BASE+[e];r={**dict(zz['rows']),61:2,97:2,3169:e};fs=FACTORS[e];p=max(fs)
        assert R.C.sigma(3169,e)==prod(fs) and all(ck(q) for q in fs)
        ax=exact_split(r,p,E.split(r,p));hints=(*fixed,*fs,37,61,97,3169,13,3)
        leaves=[assess({**r,p:i},s+[p,i],hints) for i in ax['spectrum']] if price else []
        z=dict(scope=s,split=ax,leaves=leaves,closed=price and all(w['closed'] for w in leaves),remaining=[s+[p,j] for j in ax['spectrum'] if not price or not next(w['closed'] for w in leaves if w['scope'][-1]==j)])
        print(e,len(ax['spectrum']),[w[-1] for w in z['remaining']],file=sys.stderr,flush=True);out.append(z)
    return dict(scope=BASE,results=out)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('heights',type=int,nargs='*');p.add_argument('--price',action='store_true');a=p.parse_args();assert __debug__;print(json.dumps(work(a.heights or sorted(FACTORS),a.price),sort_keys=True))
