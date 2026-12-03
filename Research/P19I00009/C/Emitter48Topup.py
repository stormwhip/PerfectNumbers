"""Exact all-window emitter top-up cap, independent of any Euler candidate scan."""
from fractions import Fraction
from math import prod
from pathlib import Path
import json
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Emitter48Plan import V, CELLS, RMIN, verified_roughness
from PairedPrice import root
from LargeOrder import lift
from functools import cache
from math import gcd


def domains(all_reserve=False, *, full=None):
    assert __debug__
    X,D,_,g,k,owners,_,rows=V.data()
    Z,one,U=V.blocks(owners,D)
    assert one==1
    if full is None:
        rough=verified_roughness()
    else:
        # The compact proof needs neither downstream receipt nor mask census.
        assert Z%19 and V.R.C.sigma(V.T,18)%Z==0
        assert all(Z%a for a in range(39,RMIN,38))
        rough=RMIN
    joint=prod(min(row[1] for row in a) for a in rows.values())
    if full is not None:
        assert not all_reserve
        jdata=full; J=10001; cells=set(V.cols(full)); prior={}
    else:
        reserve=json.loads((H/'Exterior48ReserveReceipt.json').read_bytes())['with_parity']
        assert reserve['named_coordinates']==0 and len(reserve['windows'])==30
        prior=V.cols(reserve)
        if all_reserve:
            jdata=reserve; J=10001; cells=set(prior)
        else:
            jdata=json.loads((H/'Exterior48Cyclo10BReceipt.json').read_bytes()); J=10_000_000_001; cells=CELLS
    assert jdata['parity']==[J,1,J] and jdata['named_coordinates']==0
    w=V.cols(jdata)
    B=V.R.B
    for j,v in cells:
        if (j,v) in prior:assert prior[j,v][0]<=w[j,v][0]<=w[j,v][1]<=prior[j,v][1]
        # If r belongs to the other block or is exterior to D, its input
        # is disjoint from D/U. Exclude that by strict ordinary abundance.
        assert 2*(X*D//U)*(2*V.T**j*V.S**v*w[j,v][0]-1)**2>=3*B
    budget=B//(X*(D//Z)*joint*J)
    bank=V.losses(V.T,V.S,g,k,B//X,tuple(set(V.FIX)|set(owners)),False)[0]
    raw=Fraction(X*V.T**(2*g)*V.S**(2*k)*prod(owners.values()),bank)
    for j,v in sorted(cells):
        M=V.T**j*V.S**v
        a,b=w[j,v];q0=2*M*a-1; qcap=budget//q0
        Mmin=Fraction(2*q0*q0)*raw/(3*B*M*M)
        Mmax=(3*budget-1)//(2*q0*q0)
        shapes=[]
        for i in range(g-j+1):
            for u in range(k-v+1):
                H0=V.T**i*V.S**u
                if not Mmin<=H0<=Mmax:continue
                # r^e > 2qH/3 > |Z|. Thus e exceeds c=v_r(D)=v_r(Z).
                # Retain the whole prepaid product, named top-ups, and U's
                # nonsquare allowance. The emitter owes a further factor r.
                assert 2*q0*H0>3*Z
                cap=qcap//Z
                assert 0<cap<H0
                es=[]
                for e in range(2,qcap.bit_length()+1,2):
                    if rough**e>qcap:break
                    lo=max(rough,root(2*q0*H0//3,e)+1)
                    hi=min(cap,root(qcap,e))
                    if lo<=hi:es.append((e,lo,hi))
                shapes.append((i,u,es))
        yield (j,v), M, q0, Z, shapes

@cache
def residues(p, j, e):
    if not j:return (0,)
    n=p**j
    assert p>e+1
    found=[]
    for d in range(3,e+2,2):
        if (e+1)%d or (p-1)%d:continue
        z=lift(p,d,j)
        assert len(z)==len(set(z))==sum(gcd(a,d)==1 for a in range(1,d))
        assert all(0<r<n and pow(r,d,n)==1 and all(pow(r,a,p)!=1 for a in range(1,d) if d%a==0) for r in z)
        found.extend(z)
    assert len(found)==len(set(found))
    return tuple(found)


def verify(all_reserve=False, *, full=None):
    out=[]
    for key,M,q0,Z,shapes in domains(all_reserve,full=full):
        stats={'scope':key,'shapes':len(shapes),'tested_crt_classes':0,'inside':0,'open':[]}
        for i,u,es in shapes:
            A=V.T**i; B=V.S**u; H0=A*B
            inv=pow(A,-1,B) if B>1 else 0
            for e,lo,hi in es:
                assert 0<lo<=hi<H0
                if i and u:
                    ra,rb=residues(V.T,i,e),residues(V.S,u,e)
                    z=(a+A*((b-a)*inv%B) for a in ra for b in rb)
                elif i:z=iter(residues(V.T,i,e))
                else:z=iter(residues(V.S,u,e))
                for r in z:
                    stats['tested_crt_classes']+=1
                    if not(lo<=r<=hi) or r%38!=1:continue
                    stats['inside']+=1
                    if Z%r==0:stats['open'].append((i,u,e,r))
        assert stats['tested_crt_classes']>0
        out.append(stats)
    scopes={tuple(s['scope']) for s in out}
    assert len(scopes)==len(out)
    if full is not None:assert scopes==V.cols(full).keys()
    elif all_reserve:assert len(scopes)==30 and CELLS<=scopes
    else:assert scopes==CELLS
    return {'checked':len(out),'closed':all(not s['open'] for s in out),'cells':out}

if __name__=='__main__':
    result=verify('--all-reserve' in sys.argv)
    if '--check' in sys.argv:assert result['closed']
    print(json.dumps(result))
