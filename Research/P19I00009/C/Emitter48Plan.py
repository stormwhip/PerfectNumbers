"""Bound possible ordinary emitter exponents and T,S residue search costs; no q scan."""
from fractions import Fraction
from math import gcd, lcm, prod
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
import Exterior48Reserve as V
from PairedPrice import root

CELLS={(5,41),(6,33),(7,25),(8,16),(9,8),(10,0)}
RMIN=10_000_001
EXPECTED={k:((3,5,7,11,19,31,61) if k[0]<8 else (3,19,31)) for k in CELLS}


def census(rough):
    X,D,ext,g,k,owners,_,rows=V.data()
    Z,unit,U=V.blocks(owners,D)
    assert unit==1 and Z%19 and rough>=3
    E=prod(min(a[1] for a in cs) for cs in rows.values()); B=V.R.B
    # Emitter in Z. Pay U completely, plus the independently proved parity factor.
    budget=B//(X*(D//Z)*E*10000000001)
    # A second ceiling: in the pricing ledger erase this anonymous ordinary
    # row's share only, keeping the generic rebate bank unchanged.
    bank=V.losses(V.T,V.S,g,k,B//X,tuple(set(V.FIX)|set(owners)),False)[0]
    raw=Fraction(X*V.T**(2*g)*V.S**(2*k)*prod(owners.values()),bank)
    w=V.cols(json.loads((C/'Exterior48Cyclo10BReceipt.json').read_bytes()))
    out=[]
    from functools import cache
    @cache
    def phi(d):return sum(gcd(z,d)==1 for z in range(1,d))
    for j,v in sorted(CELLS):
        M=V.T**j*V.S**v; a,b=w[j,v]; q0=2*M*a-1
        # The lower limit on H comes from an independent price on q and its emitter.
        Hmin=Fraction(2*q0*q0)*raw/(3*B*M*M)
        Hmax=(3*budget-1)//(2*q0*q0)
        qcap=budget//q0
        Es={}; certain=0; ct=0; raw_count=0; os=set(); orders_by_shape={}
        qhi=2*M*b-1
        assert qhi>q0>qcap.bit_length()+2
        assert min(V.T,V.S)>qcap.bit_length()+2
        for e in range(2,qcap.bit_length()+1,2):
            if rough**e>qcap:break
            # Pessimistically count every order d|e+1, gcd(d,2)=1. Counts
            # are upper bounds; some candidate orders may not divide q-1.
            ds=[d for d in range(3,e+2,2) if (e+1)%d==0]
            t_orders=[d for d in ds if (V.T-1)%d==0]
            s_orders=[d for d in ds if (V.S-1)%d==0]
            Pt=sum(map(phi,t_orders)); Ps=sum(map(phi,s_orders))
            rhi=root(qcap,e)
            possible=[]
            for d in ds:
                if gcd(M,d)!=1 or (rhi+1)**phi(d)<q0:continue
                # q-1=2(M*m-1); m odd, and its interval must meet the residue.
                first=a+(pow(M,-1,d)-a)%d
                if first%2==0:first+=d
                if first<=b:possible.append(d)
            if not possible:continue
            for i in range(g-j+1):
                for u in range(k-v+1):
                    H=V.T**i*V.S**u
                    if not Hmin<=H<=Hmax:continue
                    n=(Pt if i else 1)*(Ps if u else 1)
                    if not n:continue
                    lo=max(root((2*q0*H)//3,e)+1,rough)
                    if lo>rhi:continue
                    stride=lcm(38,H)
                    nt=n*((rhi-lo)//stride+1)
                    Es[e]=Es.get(e,0)+1;ct+=1;raw_count+=nt;certain+=rhi<stride
                    os.update(possible)
                    orders_by_shape.setdefault((i,u),set()).update(possible)
        # If a smaller accepted divisor divides d, the d-congruence is
        # already covered by the smaller one; only these masks need sieving.
        mask=sorted(d for d in os if all(d%c for c in os if c<d))
        out.append(dict(cell=[j,v],e_count=len(Es),e_min=min(Es,default=None),e_max=max(Es,default=None),
                        cases=ct,unique_lift_cases=certain,raw_count_digits=len(str(raw_count))-1,
                        shapes=len(orders_by_shape),shape_list=[[i,u] for i,u in sorted(orders_by_shape)],
                        order_count=len(os),mask=mask,
                        mod_union_bound=str(sum(Fraction(1,d) for d in mask))))
    return out

def verified_roughness():
    X,D,_,_,_,owners,_,_=V.data()
    Z,one,U=V.blocks(owners,D)
    assert one==1 and Z%19 and V.R.C.sigma(V.T,18)%Z==0
    # Verify large-block confinement here, rather than silently assume it.
    reserve=json.loads((C/'Exterior48ReserveReceipt.json').read_bytes())['with_parity']
    assert reserve['named_coordinates']==0
    windows=V.cols(reserve)
    assert CELLS<=windows.keys()
    for j,v in CELLS:
        q0=2*V.T**j*V.S**v*windows[j,v][0]-1
        assert 2*(X*D//U)*q0*q0>=3*V.R.B
    # All prime factors are 1 modulo 38. Testing composites as well only
    # makes this lower bound weaker. This is roughness, not odd valuation.
    assert all(Z%a for a in range(39,RMIN,38))
    return RMIN


def necessary_masks():
    """Masks on the priced windows. For prime q=2*T^j*S^v*m-1,
    every eligible emitter implies (T^j*S^v*m-1)%d==0 for some returned d.
    Does not authenticate primality or assert an emitter exists.
    """
    out={tuple(z['cell']):tuple(z['mask']) for z in census(verified_roughness())}
    assert out==EXPECTED
    return out


if __name__=='__main__':
    assert __debug__
    z={'residue_only':census(39),'proved_trial_roughness':census(verified_roughness())}
    if '--check' in sys.argv:assert z==json.loads((C/'Emitter48PlanReceipt.json').read_bytes())
    if '--masks' in sys.argv:
        out={tuple(r['cell']):tuple(r['mask']) for r in z['proved_trial_roughness']}
        assert out==EXPECTED
        z=[[j,v,*out[j,v]] for j,v in sorted(out)]
    print(json.dumps(z,indent=2))
