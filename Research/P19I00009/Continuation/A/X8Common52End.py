"""Exact x8 3389-height52 common square child terminal spectrum."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X8CommonOwner as C
from X8CommonOwner import P,A,G,small_rows,sigma,ls,H,U,PrimeRegistry

Q=865364749
L=37760792691490397047866660853151
K={4:(14851,L),6:(588743,2140139),12:(521,),16:(9283,),18:(1103,2053,6841,8513)}


def run():
    d=Path(__file__).resolve().parent;r=json.loads((d/'X8Common52Chain.json').read_bytes());R=PrimeRegistry({str(L):r});assert R(L)
    chk=P.cert
    def cert(q):return R(q) if q==L else chk(q)
    (e,sc,B,s,t,b,ban),=P.branches((52,));assert e==52 and sigma(U,2)==prod(H[2]) and all(cert(q) for q in H[2])
    _,x,y=next(v for v in ls(B,s,t,U) if v[0]==2);b|=set(H[2]);sc+=[U,2]
    assert y.d%Q==0 and cert(Q);old=(P.cert,G.cert,G.small_rows,A.split,G.branch);P.cert,G.cert,G.small_rows,A.split=cert,cert,small_rows,ls;out=[]
    try:
        J=A.classes(B,x,y,tuple(sorted(q for q in b if y.d%q==0)),ban);live=sorted({k for _,E in J.values() for k in E[Q]});assert live==[4,6,10,12,16,18]
        for k,u,w in ls(B,x,y,Q):
            if k not in live:continue
            h=K.get(k,());assert sigma(Q,k)%prod(h)==0 and all(cert(r) for r in h)
            if k==4:assert sigma(Q,k)==prod(h)
            G.branch=lambda *_:(sc+[Q,k],B,u,w,b|set(h),ban)
            z=G.run(0,0);out.append(dict(z,height=k));print(k,z,flush=True,file=sys.stderr)
    finally:P.cert,G.cert,G.small_rows,A.split,G.branch=old
    assert [r['height'] for r in out]==live and all(r['scope']==sc+[Q,r['height']] for r in out)
    o=[r['height'] for r in out if not r['closed']]
    return dict(scope=sc,owner=Q,live=live,results=out,open=o,closed=not o,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8Common52EndReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
