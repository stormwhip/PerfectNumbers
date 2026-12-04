"""Scoped h2 support and high three-target cuts; untested children stay open."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from LowF18 import exponents,support,scope,factors,init,T,S
from Multi import mixed
from Axis import exact

P=206803
PRE=(82,84,88,90)

def run(heights=PRE):
    assert __debug__;init();rows=scope(2);ff=factors(2)
    c,tail,axis=exponents(rows,P);assert (c,tail,axis)==(1,183,list(range(2,91,2)))
    bysupport=[e for e in axis if support(rows|{P:e},ff)['closed']]
    assert bysupport==list(range(2,91,6))
    pending=set(axis)-set(bysupport)
    assert len(set(heights))==len(heights) and set(heights)<=pending
    out=[]
    for e in heights:
        notes=support(rows|{P:e},ff);bans=notes['bans']
        row=exact(2,((P,e),),banned=bans)
        if not row['closed']:row=mixed(2,rows|{P:e},lim=100,receivers=(T,S,P),banned=bans)
        assert row['scope']==[18,2,P,e]; out.append(row)
        print(f'h2/{P}^{e} closed={row["closed"]}',file=sys.stderr,flush=True)
    pending-={r['scope'][-1] for r in out if r['closed']}
    return dict(scope=[18,2],owner=P,axis=axis,tail=tail,closed=not pending,remaining=sorted(pending),support=bysupport,proofs=out)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('e',type=int,nargs='*');a.add_argument('--check',action='store_true');p=a.parse_args()
    z=run(tuple(p.e) or PRE)
    if p.check:assert not p.e and len(z['remaining'])==26 and [r['scope'][-1] for r in z['proofs'] if r['closed']]==list(PRE)
    print(json.dumps(z,sort_keys=True))
