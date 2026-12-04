"""Bounded x40/x42 h78-style prepaid exterior-emitter geometry (no closure assertion)."""
import json
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from itertools import product
from math import gcd,isqrt,lcm,prod
from pathlib import Path
import runpy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import HERE, PAIRED, seed, V, BASE
sys.path.insert(0,str(PAIRED))
from BanCost import T,admissible_ratio,theorem
C=T.R.C
assert __debug__ and theorem()
A=43534329360652033; S=T.R.SECOND[2]; P=719850697
H={36:(223,2887,12211,4178633),40:(3527,15485783,5410588823502006961),42:(173,)}

def floor(q):return len(str(int(q)))-1

def solve(x, windows=False):
    b,st=V._seed(seed(2,x),BASE); ar=V._arithmetic(st)
    X,out,D=ar.x,ar.sigma,ar.d; cap=b//X; ext=cap//D; rows=dict(st.exact)
    targets=(P,A,T.R.T,S); gaps=tuple(rows[p]-C.valuation(out,p) for p in targets)
    hints=(181,499,15901,38167,38239,418699)+H[x]
    old,registry=T.ratio,T.O.owner_registry
    T.ratio=admissible_ratio; T.O.owner_registry=lambda:BASE
    try: raw,discount,owners,_,gg=T.cost(rows,targets,hints=hints,details=True)
    finally:T.ratio,T.O.owner_registry=old,registry
    assert tuple(gg)==gaps
    unknown=D//prod(p**C.valuation(D,p) for p in owners)
    blocks=[]
    for p,k in [(S,7),(P,x+1)]:
        Z=gcd(C.sigma(p,k-1),unknown)
        assert BASE(k) and Z>1 and Z%k and p%k!=1
        blocks.append((k,Z))
    assert gcd(blocks[0][1],blocks[1][1])==1 and prod(Z for _,Z in blocks)==unknown
    top={}; opts={}; named_euler=0
    for r in owners:
        c=C.valuation(D,r); choices=[]; odd=[]
        for e in range(c,cap.bit_length()+1):
            d=r**(e-c)
            if d>ext:break
            z=C.sigma(r,e); val=admissible_ratio(r,e,targets,gaps,rows,out)
            if val is None:continue
            if not e%2:choices.append((tuple(C.valuation(z,t) for t in targets),d,z,val))
            elif e%4==r%4==1:odd.append(val)
        assert choices and min(v for _,_,_,v in choices)==owners[r]
        opts[r]=choices;top[r]=min(d for _,d,_,_ in choices)
        named_euler+=sum(raw*z<=b*owners[r] for z in odd)
    E=prod(top.values())
    def lower(k,Z):
        # Every divisor base in this peeled Phi_k is 1 mod 2k. Trial checks
        # only candidates in that progression, so the cutoff is unconditional.
        lo=2*k+1
        while lo<25000 and Z%lo:lo+=2*k
        return 1 if isqrt(Z)**2==Z else lo
    prefix=[lower(k,Z) for k,Z in blocks]; pc=prod(prefix)
    coordinates=interior=external=named=0; pair=[0]*(len(blocks)+1); short=[0]*len(blocks)
    U=[ext//(E*pc), *(b//(X*(D//Z)*E*(pc//f)) for (_,Z),f in zip(blocks,prefix))]
    imods=[lcm(4,2*k) for k,_ in blocks]
    column=[(w,ext//((E//top[r])*d*pc),v.numerator*owners[r].denominator,
             v.denominator*owners[r].numerator,Z) for r,ls in opts.items() for w,d,Z,v in ls]
    # Ignore named options with no positive Euler cap even at their own most
    # generous complementary divisor. The list is only used in an upper envelope.
    column=[c for c in column if c[1]>=5]
    vecs=[(v,prod(t**j for t,j in zip(targets,v))) for v in product(*(range(g+1) for g in gaps))]
    ret=sorted((M,v) for v,M in vecs); masses=[M for M,_ in ret]
    rn,rd=raw.numerator,raw.denominator
    merged=[{} for _ in blocks]
    for v,M in vecs:
        q0=max(5,2*M-1); hi=b*M*M*rd//rn
        if q0>hi:continue
        coordinates+=1
        for (k,Z),m in zip(blocks,imods):
            d=gcd(M,m)
            if (1-q0)%d:continue
            j=0 if m==d else ((1-q0)//d)*pow(M//d,-1,m//d)%(m//d)
            q=q0+j*M
            if q<=hi and q*((-Z)%M or M)<=Z:interior+=1
        if q0>ext//(E*pc):continue
        external+=1
        if any(q0<=ac and q0*rn*n<=b*M*M*rd*d and q0*((-Z)%M or M)<=Z
               and all(i+j<=g for i,j,g in zip(v,w,gaps)) for w,ac,n,d,Z in column):named+=1
        # Only exterior emitting r can be in this empty slot, or a single
        # authenticated peeled block. All other block top-ups stay prepaid.
        hden=3*b*M*M*rd
        hmin=(2*q0*q0*rn+hden-1)//hden
        end=(3*max(U)-1)//(2*q0*q0)
        for L,w in ret[bisect_left(masses,hmin):bisect_right(masses,end)]:
            if any(i+j>g for i,j,g in zip(v,w,gaps)):continue
            for i,u in enumerate(U):
                if 2*q0*q0*L>=3*u:continue
                pair[i]+=1
                if i:
                    Z=blocks[i-1][1]
                    if windows:merged[i-1][w]=min(q0,merged[i-1].get(w,q0))
                    if 2*q0*L>3*Z and u//q0//Z<L:short[i-1]+=1
    result=dict(x=x,gaps=gaps,named_owners=len(owners),named_topup_floor=floor(E),
                paid_ext_floor=floor(ext//E//pc), nonlinear_floor=floor(raw/discount),
                blocks=[(k,floor(Z)) for k,Z in blocks],parity=prefix,coordinates=coordinates,
                possible_internal_block_positions=interior,exterior_coordinates=external,named_emitter_envelopes=named,named_euler=named_euler,
                emitter_pairs=pair,single_residue_windows=short)
    return (result,targets,blocks,U[1:],merged) if windows else result

if __name__=='__main__':
    for x in map(int,sys.argv[1:] or ('40','42')):print(json.dumps(solve(x)),flush=True)
