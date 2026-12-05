"""Close the x4 final square pair's second-owner height-two child."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SquareSecondOwner import A,G,AXES,OWNER,H,split,cert,small_rows

FAR=708320456861428949449


def run():
    sc,B,st,c,b,ban=G.branch(2,2);p=AXES[2,2];s,a=G.advance(B,st,c,p,4)
    s,a=next((x,y) for k,x,y in split(B,s,a,OWNER) if k==2);sc+=[p,4,OWNER,2]
    assert G.sigma(OWNER,2)==prod(H) and all(cert(q) for q in H) and a.d%FAR==0
    assert G.sigma(p,4)%9328282681==0 and cert(9328282681)
    bank=b|{9328282681}|set(H);n=tuple(sorted(q for q in bank if a.d%q==0));assert FAR in n
    old=G.branch,G.cert,G.small_rows,A.split;G.cert,G.small_rows,A.split=cert,small_rows,split;out=[]
    try:
        local=A.classes(B,s,a,n,ban);live=sorted({i for _,J in local.values() for i in J[FAR]});assert live==[6,12,16,18]
        for k,x,y in split(B,s,a,FAR):
            if k not in live:continue
            g=tuple(q for q in G.T.O.primes(20000) if q>2 and G.sigma(FAR,k)%q==0);assert G.sigma(FAR,k)%prod(g)==0 and all(cert(q) for q in g)
            G.branch=lambda *_:(sc+[FAR,k],B,x,y,bank|set(g),ban)
            v=G.run(0,0);assert v['scope']==sc+[FAR,k] and v['closed'];out.append(dict(height=k,**v))
    finally:G.branch,G.cert,G.small_rows,A.split=old
    assert live==[r['height'] for r in out]
    return dict(scope=sc,owner=FAR,live=live,results=out,open=[],closed=True,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4SquareThirdOwnerReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
