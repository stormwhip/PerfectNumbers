"""Scope h52 P10 alternate obligatory Φ53 owner and its two lowest children."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H52Narrow as Base
from H52Narrow import E,O,R,prod,P,Q
from H58Fourth import registry,HERE

FACT={2:(110832511819,213196498087),4:(5,25931,495624757571,8688648407798374374541504901)}
SPEC={2:list(range(2,29,2)),4:[1,2,4,5,6,8,9,10]}
RFACT={2:(3,19,797416610469708616801),4:(251,4591,21006941,85344676643778538396451900389841),
       6:(281,290473,359549)}


def run(b,c,mode='carrier'):
    assert __debug__ and b in FACT
    original=Base.setup;scope=[]
    r,h,q,es=original(10,b);assert q==153717609251 and es==list(range(2,31,2))
    old=O.owner_registry;reg=old();paths=(HERE/'H52P10Prime.json',)
    if b==2 and c in RFACT:paths=(*paths,HERE/'H52P10LowPrimes.json')
    cert=registry(paths);O.owner_registry=lambda:lambda p:reg(p) or cert(p)
    try:
        f=FACT[b];w=f[-1];assert all(O.owner_registry()(p) for p in f) and prod(f)==R.C.sigma(q,b)
        assert E.split(r,w)==SPEC[b] and (c is None or c in SPEC[b])
        if c is not None:r[w]=c;scope=[w,c]
        if b==2 and c in RFACT:
            g=RFACT[c];assert R.C.sigma(w,c)%prod(g)==0 and all(O.owner_registry()(p) for p in g)
            if c in (2,4):assert R.C.sigma(w,c)==prod(g)
            h=(*h,*g)
        def seed(a,k):
            assert a==10 and k==b
            return r,(*h,*f),q,es
        Base.setup=seed
        z=Base.run(10,b,mode)
        assert z['scope']==[12,52,P,10,q,b];z['scope'].extend(scope)
        return z
    finally:Base.setup=original;O.owner_registry=old


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('b',type=int,choices=FACT);p.add_argument('c',type=int,nargs='*');p.add_argument('--mode',choices=('pair','primary','latest','carrier','tight'),default='carrier');p.add_argument('--seconds',type=int,default=50);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:
        c,=a.c;print(json.dumps(run(a.b,c or None,a.mode),sort_keys=True),flush=True);return
    for c in a.c or SPEC[a.b]:
        try:subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.b),str(c),'--mode',a.mode,'--worker'],check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(b=a.b,c=c,status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(b=a.b,c=c,status='GUARD')),flush=True)


if __name__=='__main__':main()
