"""Exact leave-one-out ordering and controlled terminal split for low h1 leaves."""
from fractions import Fraction
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroLagrange import prepare
from H1ZeroScaled import census
from H1ZeroMarket import P,T,Q,B,sig_mod,max_power,small_data
from H1Zero14 import run as parent


def market(fixed,cols,den,gaps,skip=None,work_cap=2_000_000):
    # dp holds exact affordable *relaxation*, not actual complete inputs.
    dp={(0,)*len(gaps):(1,())}
    work=0
    for p,must,col in cols:
        pos={} if must else dp.copy()
        for v,(a,path) in dp.items():
            for row,w in col.items():
                if p==skip and row[-1]:continue
                work+=1
                if work>work_cap:return False
                vv=tuple(i+j for i,j in zip(v,row))
                if any(i>j for i,j in zip(vv,gaps)):continue
                ww=a*w
                if vv not in pos or ww<pos[vv][0]:
                    pos[vv]=(ww,path+((p,w,row),))
        dp=pos
    if not dp:return None
    low,v,path=min((fixed*Fraction(w*w,den(v)),v,path) for v,(w,path) in dp.items())
    return low,v,path


def rank(e,L,bases,rt):
    z=prepare(e,L,bases,rt)
    assert z is not None
    fixed,_,_,gaps,den,cols=z
    best=market(fixed,cols,den,gaps)
    assert best not in (None,False)
    fmt=lambda x:(len(str(x.numerator//x.denominator))-1)//2
    chosen=[p for p,w,v in best[2] if v[-1]]
    ranking=[]
    for p in chosen:
        v=market(fixed,cols,den,gaps,skip=p)
        if v is False:continue
        ranking.append((p,None if v is None else v[0]))
    ranking.sort(key=lambda z:(z[1] is None,z[1] or 0),reverse=True)
    out=[dict(p=p,absence_closed=lb is None or lb>B*B,absence_floor=None if lb is None else fmt(lb)) for p,lb in ranking]
    path=[[p,P.val(w,p),list(v)] for p,w,v in best[2]]
    return dict(e=e,floor=fmt(best[0]),path=path,rank=out)


def run(es=(28,26),L=1_048_576):
    assert __debug__
    old=parent()['remaining']; assert set(es)<=set(old) and 0<len(es)<=4
    outer=P.outer_capacity(); C=max_power(max_power(outer,3)+1,5)
    bases,diag=census(outer,17,29,C,L)
    if bases is None:return dict(scope=[18,1,0],complete=False,diagnostic=diag)
    _,rt=small_data()
    return dict(scope=[18,1,0],complete=True,scale=L,diagnostic=diag,rows=[rank(e,L,bases,rt) for e in es])


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('e',type=int,nargs='*')
    x=a.parse_args(); print(json.dumps(run(tuple(x.e) or (28,26)),sort_keys=True,separators=(',',':')))
