"""Final h14 double-square parent, with both remaining primality certificates."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H14Remaining as K
L=116506025650864828895103160500601
M=77107523374519805709711562060550112000995772778911140732359786955580338899


def setup():
    r,s,h=K.setup((2,2));old=K.H.O.owner_registry();ec=K.H.registry((HERE/'H14LastSquarePrimes.json',));K.H.O.owner_registry=lambda:lambda p:old(p) or ec(p)
    assert ec(L) and ec(M) and 3*31*L*M==K.H.R.C.sigma(K.H.Q,2)
    return r,s,(*h,31,L,M)


def check():
    r,s,h=setup();v=58253012825432414447551580250301;q=20946609033412920559144348997204442618844093814213710026301
    old=K.H.O.owner_registry();ec=K.H.registry(tuple(HERE/n for n in ('H14LastEulerPrime.json','H14LastEulerSquarePrime.json')));K.H.O.owner_registry=lambda:lambda p:old(p) or ec(p)
    assert ec(v) and ec(q) and L+1==2*v and K.H.R.C.sigma(v,2)==3*54001*q
    assert K.H.R.C.sigma(M,2)%(7537*32836873)==0
    hints=(*h,7537,32836873,v,54001,q);axes={M:[2,4,6],L:[1,2,4,5,6,8,9,10,12,13],v:[2,4,6,8,10,12],q:[2,4,6]}
    def visit(w,path,p):
        ax=K.exact_split(w,p,axes[p]);kids=[]
        for e in ax['spectrum']:
            rr={**w,p:e};ss=path+[p,e];n={(M,2):L,(L,1):v,(v,2):q}.get((p,e))
            kids.append(visit(rr,ss,n) if n else K.close_leaf(rr,ss,hints))
        assert all(c['closed'] for c in kids);return dict(scope=path,split=ax,leaves=kids,closed=True)
    return visit(r,s,M)


if __name__=='__main__':print(json.dumps(check()))
