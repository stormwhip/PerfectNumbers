"""Exact terminal 25-digit owner grid for the sole x4 primary-square residue."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SquareSecondOwner import A,G,X,AXES,OWNER,cert,split,small_rows,lower
from TypedExtensionFollowOn import run as parent
from BigPrime import PrimeRegistry
import X4DeepPaid as DP

R=1879932123748085827075237
S=38548153549488921712030128208207
U=69006515999874211756597757867455959950448304414448422798041101857103000251583848539375152739641
G2=(3,26203,1166295194689,S)
G4=(181,U)


def run(selected):
    P=Path(__file__).resolve().parent;d={}
    for name in ('X4SquareFinalChainDraft.jsonl','X4UltimateChainsDraft.jsonl','X4UltimatePrime2.json'):
        for l in (P/name).read_bytes().splitlines():
            z=json.loads(l)
            if isinstance(z,list):d[str(z[0][0])]=z
    E=PrimeRegistry(d);assert set(d)==set(map(str,(R,S,U))) and all(E(p) for p in (R,S,U))
    def check(q):return E(q) if str(q) in d else cert(q)
    sc,B,st,c,b,ban=G.branch(2,2);p=AXES[2,2];s,a=G.advance(B,st,c,p,4);s,a=next((x,y) for k,x,y in split(B,s,a,OWNER) if k==6);sc+=[p,4,OWNER,6]
    previous=parent(False)['x4']['square_residual_scopes'];assert len(previous)==1 and previous[0]['scope']==sc
    assert G.sigma(OWNER,6)%(1051*R)==0 and a.d%R==0 and G.sigma(p,4)%9328282681==0 and all(check(q) for q in (1051,R,9328282681))
    Z=b|{R,1051,9328282681};F=X.F;old=(F.small_rows,F.certify,X.lower,G.branch,G.small_rows,G.cert,A.split,DP.cert)
    F.small_rows,F.certify,X.lower,G.small_rows,G.cert,A.split,DP.cert=small_rows,check,lambda T,r,t,h:lower(T,r,t,h,B),small_rows,check,DP.split,check;out=[]
    try:
        J=tuple(sorted(q for q in Z if a.d%q==0));C=A.classes(B,s,a,J,ban)
        live=sorted({k for _,E in C.values() for k in E[R]});assert live==[1,2,4,5,8,9,10,12]
        assert len(set(selected))==len(selected) and set(selected)<=set(live)
        for k,x,y in DP.split(B,s,a,R):
            if k not in selected:continue
            W={2:G2,4:G4,8:G2+(3,19,577)}.get(k)
            if W is None:W=tuple(q for q in G.T.O.primes(20000) if q>2 and G.sigma(R,k)%q==0)
            assert G.sigma(R,k)%prod(W)==0 and all(check(q) for q in W)
            if k in (2,4):assert G.sigma(R,k)==prod(W)
            tsc=sc+[R,k];bb=Z|set(W)
            if k==4:
                v=[]
                for j,u,w in DP.split(B,x,y,U):
                    bad=[q for q in sorted(ban) if w.sigma%q==0]
                    if bad:r=dict(closed=True,banned_output=bad)
                    else:
                        H=tuple(q for q in G.T.O.primes(20000) if q>2 and G.sigma(U,j)%q==0);assert G.sigma(U,j)%prod(H)==0 and all(check(q) for q in H)
                        assert u.euler;r=X.price(B,u,w,bb|set(H))
                    v.append(dict(r,height=j,scope=tsc+[U,j]))
                assert [r['height'] for r in v]==[1,2];z=dict(closed=all(r['closed'] for r in v),nested_owner=U,nested=v)
            else:
                n={q:G.T.R.C.valuation(y.d,q) for q in bb if y.d%q==0};D=A.classes(B,x,y,tuple(sorted(n)),ban)
                vals=[y.x*y.d*prod(q**(e[0]-n[q]) for q,e in M.items()) for _,M in D.values()]
                if k%2:
                    assert x.euler
                    z=dict(closed=True,reason='paid size',floor=len(str(min(vals)))-1) if vals and min(vals)>B else X.price(B,x,y,bb)
                else:
                    G.branch=lambda *_:(tsc,B,x,y,bb,ban);z=G.run(0,0)
            out.append(dict(z,height=k,scope=tsc));print(k,z,flush=True,file=sys.stderr)
    finally:F.small_rows,F.certify,X.lower,G.branch,G.small_rows,G.cert,A.split,DP.cert=old
    assert [r['height'] for r in out]==selected
    done={r['height'] for r in out if r['closed']}
    return dict(scope=sc,owner=R,live=live,results=out,open=[e for e in live if e not in done],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('heights',nargs='+',type=int);p.add_argument('--check',type=Path);a=p.parse_args();z=run(a.heights)
    if a.check:assert z==json.loads(a.check.read_bytes())
    print(json.dumps(z,sort_keys=True))
