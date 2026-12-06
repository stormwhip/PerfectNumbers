"""Resolve exact descendants of the four terminal anchor scopes."""
import argparse,json,subprocess,sys
from pathlib import Path
from functools import cache
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Anchor3169Split import assess,H,R,E,O,BASE,FACTORS,exact_split,PrimeRegistry
L=184065236096494092094574928338134239077340652559
TASK=[(2,3348577,2,(3,3737657091169)),(2,3348577,4,(86524531,1453121857811448551)),(4,1653850268201,2,(78049,1577431459,22216443433)),(16,L,2,(43,985996607929))]

def work(selected,price):
    _,_,fixed=H.K.setup(); rg=O.owner_registry(); data=json.loads((HERE/'A22Low3169Primes.json').read_bytes()); reg=PrimeRegistry(data)
    @cache
    def ck(q):return rg(q) or str(q) in data and reg(q)
    O.owner_registry=lambda:ck
    zz=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==BASE[:5]
    out=[]
    for k in selected:
        e,p,j,fs=TASK[k];s=BASE+[e,p,j];r={**dict(zz['rows']),61:2,97:2,3169:e,p:j}
        assert R.C.sigma(3169,e)==prod(FACTORS[e]) and p in FACTORS[e] and R.C.sigma(p,j)%prod(fs)==0 and all(ck(q) for q in (*fs,*FACTORS[e],p))
        hints=(*fixed,*FACTORS[e],*fs,37,61,97,3169,13,3)
        z=assess(r,s,hints);q=max(fs)
        if not z['closed']:
            ax=exact_split(r,q,E.split(r,q)); leaves=[assess({**r,q:i},s+[q,i],hints) for i in ax['spectrum']] if price else []
            z=dict(scope=s,split=ax,leaves=leaves,closed=price and all(w['closed'] for w in leaves),remaining=[s+[q,j] for j in ax['spectrum'] if not price or not next(w['closed'] for w in leaves if w['scope'][-1]==j)])
        print(k,z['closed'],[w[-1] for w in z.get('remaining',[])],file=sys.stderr,flush=True);out.append(z)
    return dict(scope=BASE,results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ids',type=int,nargs='*');p.add_argument('--price',action='store_true');a=p.parse_args();assert __debug__;print(json.dumps(work(a.ids or list(range(4)),a.price),sort_keys=True))
