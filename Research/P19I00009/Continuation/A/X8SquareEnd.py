"""Close or refine final fixed-Euler x8 square leaves with new certificates."""
import argparse,json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8SquareAxis import F,price,QF,CERT as G

R=QF[-1]
CERT={2796667304052552327310451413:(47155884649837363,),4129233860442548539417868711:(3601113029193781,),
      4815097427860968699959987017758286863525187:(4129233860442548539417868711,),
      120434522482731621181:(3647581657,487,673),22461936965513967763:(1247885386972998209,),
      117710793823040352146874559039511617:(65241786367317656959,),65241786367317656959:(30076621537903,)}
Q4=(191,10677669641093471,120434522482731621181)
SQ=(3,323928025513,620385475295021119,2796667304052552327310451413)


def run(j):
    old=F.certify;assert set(G).isdisjoint(CERT)
    def aug(q):
        if q not in CERT:return old(q)
        f=CERT[q];U=prod(f);assert (q-1)%U==0 and U*U>q and all(aug(r) for r in f)
        return all(any(pow(a,q-1,q)==1 and gcd(pow(a,(q-1)//p,q)-1,q)==1 for a in range(2,64)) for p in f)
    F.certify=aug
    try:
        sc,B,st,a,bank=F.branch(2,2);p=F.NEXT[2]
        _,st,a=next(v for v in F.split(B,st,a,p) if v[0]==2);bank|=set(F.OUT[p][2])
        _,st,c=next(v for v in F.split(B,st,a,F.Q) if v[0]==j)
        sc += [p,2,F.Q,j]
        if j==4:
            assert F.sigma(F.Q,4)%prod(Q4)==0 and all(aug(q) for q in Q4)
            return dict(scope=sc,proof=price(B,st,c,bank|set(Q4)),new_original_exclusions=[])
        assert j==2 and F.sigma(F.Q,2)==prod(QF)
        assert F.sigma(R,2)==prod(SQ) and all(aug(q) for q in SQ)
        bank|=set(QF)
        cert=F.certify
        def augmented(q):return (q in G and certify_local(q)) or (q not in G and cert(q))
        def certify_local(q):
            f=G[q];U=prod(f);assert (q-1)%U==0 and U*U>q and all(augmented(r) for r in f)
            return all(any(pow(a,q-1,q)==1 and gcd(pow(a,(q-1)//p,q)-1,q)==1 for a in range(2,64)) for p in f)
        F.certify=augmented
        axes=list(F.split(B,st,c,R));live=[];out={}
        for e,ch,v in axes:
            live.append(e);out[str(e)]=price(B,ch,v,bank|(set(SQ) if e==2 else set()))
            print(j,e,out[str(e)],file=sys.stderr,flush=True)
        return dict(scope=sc,owner=R,live=live,results=out,open=[e for e in live if not out[str(e)]['closed']],new_original_exclusions=[])
    finally:F.certify=old

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('j',type=int,choices=(2,4));ap.add_argument('--check',action='store_true');a=ap.parse_args();z=run(a.j)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X8SquareEnd{a.j}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
