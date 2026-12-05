"""Exact refinement of x4 Q2 / 331711^10, including two deeper compulsory splits."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowTwo import Q,H,FIXED,T,A,G,D,L,problem,sigma,registry,small_rows
from X4LowOwner import X,price,lower
from X4Q2MiddleCut import run as prior
from BigPrime import PrimeRegistry

U=331711
W=554565081382566277
J4=1052519130885170928121
J10=29749989962947397740171605635285144607083639499321340363409539868143649618809656840306894670068018584813066718625653587677610079602904698419945770984293
P10=32194958326224643529466605625534302483300244532404611474624628950551632268531158275363098805460118611337844127571397178219219820413946396681069132199305037703921140096061816755197240657289
P12=1146166206603330108003456801908653354826221023824900766638586531375209419377377744974326024266991514224548335377362500778732982518639262490820906081578641839643476078284232157448870233902760023910405791867421731513386703623682650760289488733214559
F0=(89,2069,286601959071341,551084089449849253,W)
F1={1:(2,277,1001020002495607),4:(2013859711,9556482961,1814911304471,2572748739804046621,J4),6:(2318611,),9:(2,277,1001020002495607),10:(11,7393,7547,32341,4659048108199,J10),12:(53,79),13:(2,113,277,2318611,1001020002495607),16:(103,),18:(229,419),21:(2,11,23,89,277,7393,7547,32341,898283,1001020002495607),22:(47,2531,259993),24:()}
FJ={J4:{1:(2,11,13,23,3221,1290853,38482973),6:(883,),10:(947,42433249,1289602458233,P10),12:(157,10271,P12),13:(2,11,13,23,883,1583,3221,1290853,38482973),16:(73951,)},J10:{1:(2,3,13,29,1433),2:(37,1669)}}


def run(selected=()):
    d=Path(__file__).resolve().parent;p0=prior(False);assert p0==json.loads((d/'X4Q2MiddleCutReceipt.json').read_bytes()) and 10 in p0['branches'][str(U)]['remaining']
    bk={str(c[0][0]):c for ln in (d/'X4Q2U331711H10Chains.jsonl').read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry();ck=lambda q:R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);old=(L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower)
    L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower=ck,L.split,ck,small_rows,lambda:ck,small_rows,ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B)
    def know(bb,a):return tuple(sorted(q for q in bb if a.d%q==0))
    def cohort(t,a,bb,ban):return A.classes(B,t,a,know(bb,a),ban)
    def vals(co,q):return sorted({h for _,I in co.values() for h in I[q]})
    def check(q,e,f,full=False):
        x=sigma(q,e); assert x%prod(f)==0 and all(ck(v) for v in f)
        if full:assert x==prod(f)
    def calc(sc,t,a,bb,ban,e):
        G.branch=lambda *_:(sc,B,t,a,bb,ban)
        x=price(B,t,a,bb) if e%2 else G.run(0,0)
        return dict(x,scope=sc,height=e)
    try:
        for q,e in ((p,6),(Q,2),(U,10)):_,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        scope=p0['scope']+[U,10];assert scope==[2,6,2,719850697,4,p,6,Q,2,U,10] and c.d%W==0;check(U,10,F0,True)
        bb=set(FIXED[4])|{Q}|set(T.O.primes(3000))|set(H[2])|set(F0);ban={5,7};co=cohort(s,c,bb,ban);assert 17 not in know(bb,c) and 17 not in dict(s.exact) and all(v*A.ratio(17,1)>2 for v,_ in co.values());ban.add(17)
        live=vals(cohort(s,c,bb,ban),W);assert live==list(F1);sel=list(selected) or live;assert set(sel)<=set(live);out=[]
        for e,t,a in L.split(B,s,c,W):
            if e not in sel:continue
            f=F1[e];check(W,e,f,e in (1,4,10));sc=scope+[W,e];names=bb|set(f)
            if e not in (4,10):x=calc(sc,t,a,names,ban,e)
            else:
                j=max(f);assert j in FJ and j in know(names,a);Hj=vals(cohort(t,a,names,ban),j);assert Hj==list(FJ[j]);ys=[]
                for k,v,b in L.split(B,t,a,j):
                    if k not in Hj:continue
                    fs=FJ[j][k];check(j,k,fs,j==J4 and k in (1,10,12));ys.append(calc(sc+[j,k],v,b,names|set(fs),ban,k))
                assert [y['height'] for y in ys]==Hj;x=dict(scope=sc,height=e,closed=all(y['closed'] for y in ys),nested_owner=j,nested_live=Hj,nested=ys)
            out.append(x);print(e,x,file=sys.stderr,flush=True)
    finally:L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows,X.F.certify,X.F.small_rows,X.F.split,X.lower=old
    assert [x['height'] for x in out]==sel;good={x['height'] for x in out if x['closed']};rem=[k for k in live if k not in good]
    return dict(scope=scope,owner=W,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('heights',type=int,nargs='*');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.heights)
    if a.check:assert not a.heights and z==json.loads(Path(__file__).with_name('X4Q2TenReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
