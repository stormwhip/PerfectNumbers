"""Exact h4 support axis and selected bounded three-target children."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from LowF18 import exponents,support,scope,factors,init,T,S
from Multi import mixed
from Axis import exact

P=13299301
HIGH=(60,61,64,66)

def run(es=HIGH):
    assert __debug__;init();rows=scope(4); ff=factors(4)
    c,tail,axis=exponents(rows,P);assert (c,tail,len(axis))==(1,135,50)
    bysupport={e for e in axis if support(rows|{P:e},ff)['closed']}
    assert bysupport=={14,20,29,41,44,62,65}
    assert len(set(es))==len(es) and set(es)<=set(axis)-bysupport
    cuts=set(bysupport)
    for e in es:
        z=exact(4,((P,e),))
        if not z['closed']:z=mixed(4,rows|{P:e},lim=100,receivers=(T,S,P))
        assert z['scope']==[18,4,P,e]
        if z['closed']:cuts.add(e)
        print(json.dumps(z),flush=True)
    return dict(scope=[18,4],owner=P,tail=tail,axis=axis,cut=sorted(cuts),remaining=sorted(set(axis)-cuts))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('e',type=int,nargs='*');a.add_argument('--check',action='store_true');p=a.parse_args()
    z=run(p.e or HIGH)
    if p.check:assert not p.e and z['cut']==[14,20,29,41,44,60,61,62,64,65,66] and len(z['remaining'])==39
    print(json.dumps(z))
