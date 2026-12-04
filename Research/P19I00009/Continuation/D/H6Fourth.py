"""Exact fourth compulsory exponent axis at h6 P²/R²/W²."""
import argparse,json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2R2 import P,R,W,hints_for,prime,Axis,Multi,Scope,exponents,init,scope,T,S,sigma
from H6FixedEuler import price
from LowF18 import support

A=7093837680099029055673664575867519657162339966723986608888761
KEY=[18,6,P,2,R,2,W,2]
AXIS=[1,2,4,5,6]
PHI2=(3345119777,18538865239,8934682162117,6401434747821780008690191631)
PART={1:PHI2,2:(12594650407,),4:(3011,8161),5:PHI2+(75277,12594650407,34930358539),6:(3067,)}

def root():
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:2,R:2,W:2}
    f=(3,79,571,771031,A)
    assert sigma(P,2)%R==0 and sigma(R,2)==3*W and sigma(W,2)==prod(f)
    assert sigma(A,1)==2*prod(PHI2)
    assert all(prime(p) for p in (*rows,*f,*PHI2))
    assert exponents(rows,A,auth=prime)==(1,14,AXIS)
    return rows,hints_for(2)+f+tuple(Scope.factors(6))

def run(es):
    rows,h=root();cuts=[];out=[]
    assert len(es)==len(set(es)) and set(es)<=set(AXIS)
    for e in es:
        f=PART[e];assert all(prime(q) and sigma(A,e)%q==0 for q in f)
        exact=rows|{A:e}; u=support(exact,h+f,auth=prime)
        if u['closed']:
            z=dict(scope=KEY+[A,e],closed=True,support=u)
        elif e%2:
            z=price(exact,h+f,KEY+[A,e],(T,S,P,R,W,A))
        else:
            z=Axis.exact(6,((P,2),(R,2),(W,2),(A,e)),h+f)
            if not z['closed']:z=Multi.mixed(6,rows|{A:e},h+f,lim=100,receivers=(T,S,A))
        assert z['scope']==KEY+[A,e]
        if z['closed']:cuts.append(e)
        out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    return dict(scope=KEY,owner=A,axis=AXIS,tail=14,cuts=sorted(cuts),remaining=sorted(set(AXIS)-set(cuts)),closed=set(cuts)==set(AXIS),results=out)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('e',type=int,nargs='*');a.add_argument('--check',action='store_true');p=a.parse_args()
    if p.check:assert not p.e
    z=run(AXIS if p.check else p.e)
    if p.check:
        assert z['closed'] and z['cuts']==AXIS and z['remaining']==[]
        assert z==json.loads((HERE/'H6FourthReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
