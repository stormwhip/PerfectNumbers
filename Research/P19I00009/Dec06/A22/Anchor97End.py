"""Try the four final degree 6/8/10 low branches, not the degree-two axis."""
import json,sys
from pathlib import Path
from functools import cache
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Anchor97 import FACTORS,assess,H,R,E,O,ROOT,SCOPE,exact_split,verify_prime
L=233633125952227544941816005841744591
BOOK={str(L):[(599554797689,1,2),(4228269369065659,1,2)]}
TASKS=((6,20241187,2,(3,72229,1890771811)),(6,20241187,4,(31,4831,147481,41949031,181170378551)),(8,240813217,2,(3,4549,4249359252781)),(10,837197335075000483,2,(3,L)))

def work():
    _,_,fixed=H.K.setup();reg=O.owner_registry()
    @cache
    def ck(q):return verify_prime(q,BOOK,reg) if str(q) in BOOK else reg(q)
    O.owner_registry=lambda:ck
    zz=json.loads(H.K.subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==SCOPE
    out=[]
    for e,p,j,fs in TASKS:
        s=SCOPE+[61,2,97,e,p,j];r={**dict(zz['rows']),61:2,97:e,p:j};assert R.C.sigma(97,e)%p==0 and R.C.sigma(p,j)==prod(fs) and all(ck(q) for q in fs)
        h=(*fixed,*FACTORS[e],*fs,37,61,97,3,13)
        z=assess(r,s,h)
        if not z['closed']:
            q=max(fs);ax=exact_split(r,q,E.split(r,q));ls=[assess({**r,q:k},s+[q,k],h) for k in ax['spectrum']]
            z=dict(scope=s,closed=all(w['closed'] for w in ls),split=ax,leaves=ls,remaining=[w['scope'] for w in ls if not w['closed']])
        out.append(z);print(e,j,z['closed'],[w[-1] for w in z.get('remaining',[])],file=sys.stderr,flush=True)
    return dict(scope=SCOPE+[61,2],results=out)

if __name__=='__main__':assert __debug__; print(json.dumps(work(),sort_keys=True))
