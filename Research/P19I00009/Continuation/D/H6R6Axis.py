"""Bounded exact compulsory-owner split at h6 P²/R^6. No unfactored support is assumed."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6RSupport import P,R,PART,Scope,prime,init,scope,sigma,hints_for,support,exponents
from H6P2R2 import Axis,Multi,T,S
from H6FixedEuler import price
from H6Primary import EV

# Only the R6-specific replay imports this bank. R4/R8 scope staging remains independent.
EV.update({
    434318714635354158828890092234069288414639522399418497627716541:(4919409490499453319671345395924045673,),
    4919409490499453319671345395924045673:(375672579195041467626029861,),
    375672579195041467626029861:(2200771,90197,3096111353,),
    1994571626903769897811:(3066017,43282874731,),
    7674009355554761491202661255399313:(120522265291066103,),
})

KEY=[18,6,P,2,R,6]
A=PART[6][0]
AXIS=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33]
FACT={1:(3,11,389,1482487),2:(1297,1116937533137079631),4:(26141,2405171),5:(3,11,389,1297,1482487,589609,8251807,99250897,1116937533137079631),6:(7,),8:(1117,1297,1093537,108854227),9:(3,11,31,389,26141,1482487,2405171,257095670921),10:(23,3257,4357,14332363),12:(6553,),14:(1297,26141,55523131,2405171),16:(103,20707),20:(7,43,463,1297),24:(101,26141,2405171),28:(59,),32:(23,1297,3257,4357,14332363)}

FACT.update({8:(1117,1297,1093537,108854227,2979561169297,1116937533137079631,7674009355554761491202661255399313),4:(26141,2405171,16734777001,1994571626903769897811),6:(7,434318714635354158828890092234069288414639522399418497627716541),12:(6553,12680036773),13:(3,7,11,29,389,2311,1482487),17:(3,11,19,37,271,389,1117,1297,249229,1482487,589609,8251807,6452011,1093537,108854227,99250897),18:(1103,231877),21:(3,11,23,389,3257,4357,5281,1482487,14332363),22:(47,139,743591),25:(3,11,131,389,6553,1482487),26:(109,1117,1297,10909,226531,1093537,108854227)})

def run(es,scan):
    assert __debug__;init();Axis.prime=Multi.prime=prime;Scope.O.owner_registry=lambda:prime
    r=scope(6)|{P:2,R:6}
    assert sigma(P,2)%R==0 and prime(A) and sigma(R,6)%A==0
    n,tail,a=exponents(r,A,auth=prime);assert (n,tail,a)==(1,67,AXIS)
    assert set(es)<=set(a) and len(es)==len(set(es))
    h=tuple(Scope.factors(6))+hints_for(2)+(A,);out=[]
    for e in es:
        f=FACT.get(e,());assert all(prime(q) and sigma(A,e)%q==0 for q in f)
        k=KEY+[A,e];rr=r|{A:e};s=support(rr,h+f,auth=prime)
        if s['closed'] or not scan:z=dict(scope=k,closed=s['closed'],support=s)
        elif e%2:z=price(rr,h+f,k,(T,S,R,A))
        else:
            z=Axis.exact(6,((P,2),(R,6),(A,e)),h+f,banned=s['bans'])
            if not z['closed']:z=Multi.mixed(6,rr,h+f,lim=100,receivers=(T,S,A),banned=s['bans'])
        assert z['scope']==k
        out.append(z);print(json.dumps(z,sort_keys=True),file=sys.stderr,flush=True)
    cut=sorted(z['scope'][-1] for z in out if z['closed']);return dict(scope=KEY,owner=A,initial=a,tail=tail,excluded=cut,remaining=sorted(set(a)-set(cut)),closed=set(cut)==set(a),results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',nargs='*',type=int);p.add_argument('--price',action='store_true');p.add_argument('--check',choices=('High','Euler','Mid'));a=p.parse_args()
    es=a.e
    if a.check:
        assert not es and not a.price
        es={'High':[33,32,30,29,28,26,25,24],'Euler':[5,1],'Mid':[22,21,20,18,17,16,14,13,9]}[a.check]
    z=run(es,a.price or bool(a.check))
    if a.check:assert json.loads(json.dumps(z))==json.loads((HERE/f'H6R6{a.check}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
