"""Further x4 primary-sextic exact local exclusions and mandatory split."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticHigh import G,Q,problem,split,small_rows,registry,sigma,FIXED,T
import X4DeepPaid as D,X8Abundance as A
from BigPrime import PrimeRegistry

U=162695651066603297443
H={46:(U,),50:(409,1951,331711,1427627,157739737),52:(1083851,2937049,4540517209)}


def run():
    P=Path(__file__).resolve().parent;b0=json.loads((P/'X4SexticHighReceipt.json').read_bytes());x=json.loads((P/'X4Sextic46Chain.json').read_bytes());R=PrimeRegistry({str(U):x});assert R(U)
    p,_,B,s,a=problem(4);_,s,c=next(v for v in split(B,s,a,p) if v[0]==6);sc=[2,6,2,719850697,4,p,6];assert b0['scope']==sc and b0['owner']==Q and set(H)<=set(b0['open'])
    b=set(FIXED[4])|{Q}|set(T.O.primes(3000));ban={5,7};j={e:(x,y) for e,x,y in split(B,s,c,Q)}
    old=G.branch,G.cert,G.small_rows,D.cert,A.split;G.cert=D.cert=lambda q:R(q) if q==U else old[1](q);A.split=D.split;G.small_rows=small_rows;out=[]
    try:
        for e,g in H.items():
            x,y=j[e];assert sigma(Q,e)%prod(g)==0 and all(G.cert(q) for q in g)
            G.branch=lambda *_:(sc+[Q,e],B,x,y,b|set(g),ban);z=G.run(0,0);assert z['scope']==sc+[Q,e]
            if e==46:
                assert y.d%U==0;z['mandatory']=U;z['mandatory_heights']=[k for k,_,_ in D.split(B,x,y,U)];assert z['mandatory_heights']==[2,4,6,8,10,12,14]
            out.append(dict(height=e,**z))
    finally:G.branch,G.cert,G.small_rows,D.cert,A.split=old
    done=[z['height'] for z in out if z['closed']];assert done==[52]
    return dict(scope=sc,owner=Q,live=b0['open'],closed_heights=done,results=out,open=[k for k in b0['open'] if k not in done],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4SexticMoreReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
