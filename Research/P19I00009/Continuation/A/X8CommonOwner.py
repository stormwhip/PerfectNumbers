"""Exact primary sextic 3389 upper children via compulsory 9163816273."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X8SexticPaid as P
from X8SexticPaid import A,G,small_rows,sigma,ls
from BigPrime import PrimeRegistry
import X8SquareAxis as X
from GroupedFast import lower

U=9163816273
L=7051889418745114050753927210739763425061
H={1:(2,41,111753857),2:(3,577,2473,22669,865364749),4:(L,),6:(337,743,20399),8:(3,3,577,2473,22669,1437193,865364749),10:(67,463),12:(13,53),13:(2,41,337,743,20399,99149),16:(17,),20:(3,43,211,337,577,743,2473,20399,22669,865364749)}


def run(e,heights=()):
    path=Path(__file__).resolve().parent;par=json.loads((path/'X8SexticEcppReceipt.json').read_bytes());assert e in par['open']
    d={}
    for ln in (path/'X8SupportChainsDraft.jsonl').read_bytes().splitlines():
        z=json.loads(ln)
        if isinstance(z,list) and z[0][0]==L:d[str(L)]=z
    R=PrimeRegistry(d);assert R(L)
    chk=P.cert
    def cert(q):return R(q) if q==L else chk(q)
    F=X.F;old=(P.cert,G.cert,G.small_rows,A.split,F.certify,F.small_rows,X.lower,G.branch)
    P.cert,G.cert,G.small_rows,A.split,F.certify,F.small_rows=cert,cert,small_rows,ls,cert,small_rows;out=[]
    try:
        (ee,sc,B,s,t,b,ban),=P.branches((e,));assert ee==e and sc==par['scope']+[par['owner'],e] and cert(U) and t.d%U==0
        X.lower=lambda T,r,z,h:lower(T,r,z,h,B)
        J=A.classes(B,s,t,tuple(sorted(q for q in b if t.d%q==0)),ban);live=sorted({k for _,E in J.values() for k in E[U]})
        selected=list(heights) if heights else live;assert len(set(selected))==len(selected) and set(selected)<=set(live)
        for k,x,y in ls(B,s,t,U):
            if k not in selected:continue
            h=H.get(k,());assert sigma(U,k)%prod(h)==0 and all(cert(q) for q in h)
            bb=b|set(h);G.branch=lambda *_:(sc+[U,k],B,x,y,bb,ban)
            z=X.price(B,x,y,bb) if k%2 else G.run(0,0)
            out.append(dict(z,scope=sc+[U,k],height=k));print(e,k,z,flush=True,file=sys.stderr)
    finally:P.cert,G.cert,G.small_rows,A.split,F.certify,F.small_rows,X.lower,G.branch=old
    assert [r['height'] for r in out]==selected
    done={r['height'] for r in out if r['closed']};remain=[k for k in live if k not in done]
    return dict(scope=sc,owner=U,live=live,results=out,open=remain,closed=not remain,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int);p.add_argument('children',nargs='*',type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height,a.children)
    if a.check:assert not a.children and z==json.loads(Path(__file__).with_name(f'X8CommonOwner{a.height}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
