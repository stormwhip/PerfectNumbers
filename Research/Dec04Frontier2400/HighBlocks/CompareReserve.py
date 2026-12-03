"""Deterministic old-window comparator; no derived reserve from untested windows."""
from collections import Counter
from functools import cache
from math import gcd
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from VerifyJoint import A, B, C, P, R, S, X, crt, lifted
sys.path[:0] = [str(HERE.parents[1] / 'GeminiMorning2400' / 'Key31x268'),
               str(HERE.parents[1] / 'Conserved2400' / 'D')]
from Verify31x268 import iroot

BLOCKS = ((A,269,29), (C,103,26))


@cache
def mx(m,E,G):
    n,j=divmod(G,E)
    return m**n*(iroot(m**j,E)+1) if j else m**n


def rows(f):
    """Match official old capacity rows, including its deliberate upward root relaxation."""
    def analyze(a,b,order_p,order_s,w):
        t,z=P**a,S**b
        m=t*z
        roots = tuple(crt(x,t,y,z) for x in (lifted(P,order_p,a) if a else (0,))
                      for y in (lifted(S,order_s,b) if b else (0,)))
        for bucket,k in ((2,1),(1,2)):
            E,G=20*w*(f*bucket-1),39*f*bucket
            g=gcd(E,G); E//=g; G//=g
            if ((R.bit_length()-1)*E >= G*m.bit_length()):
                continue
            upper=mx(m,E,G)
            for Z,ell,cubic_cap in BLOCKS:
                M=2*ell*m
                hi=min(iroot(Z//R,k),upper)
                if hi<R:
                    continue
                # The caps are about actual owners and may discard old arithmetic
                # windows, not assert the absence of their relaxed composite bases.
                s_cap=(order_s==3 and b>cubic_cap)
                both_cap=a>0 and b>0 and 10_000*M**3>Z
                reason='both-new' if s_cap and both_cap else 'cubic' if s_cap else 'joint' if both_cap else 'retained'
                for u in roots:
                    v=crt(1,2*ell,u,m)
                    lo=R+(v-R)%M
                    if lo**k*R>Z or (lo.bit_length()-1)*E>=G*m.bit_length() or lo>hi:
                        continue
                    residue=Z*pow(v,-k,M)%M
                    ka=max(R,(Z+hi**k-1)//hi**k);kb=Z//lo**k
                    ka+=(residue-ka)%M
                    n=(hi-lo)//M+1;nk=max(0,(kb-ka)//M+1)
                    yield (ell,k,a,b,w,reason,min(n,nk),lo,hi,v)
    for a in range(269):
        for b in range(102):
            if a or b:
                yield from analyze(a,b,3,3,2)
    for p,d,cap in ((P,5,268),(P,15,268),(S,269,101),(S,807,101)):
        if R**(20*(d-3)*(f-1))>=p**(cap*39*f):
            continue
        for j in range(1,cap+1):
            yield from analyze(j if p==P else 0,j if p==S else 0,d,d,d-3)
    assert all(3**(20*(p-1)*(f-1))>=p**(39*f) for p in (P,S))


def delta_width(row, inherited):
    ell,k,a,b,w,reason,_,lo,hi,v=row
    Z=A if ell==269 else C
    M=2*ell*P**a*S**b
    old=inherited.get((ell,k,a,b,w,v))
    if old is not None:
        oldlo,oldhi=old
        assert oldlo==lo and oldhi<=hi
        lo+=M*((oldhi-lo)//M+1)
    if lo>hi:
        return None
    residue=Z*pow(v,-k,M)%M
    ka=max(R,(Z+hi**k-1)//hi**k);kb=Z//lo**k
    ka+=(residue-ka)%M
    return min((hi-lo)//M+1,max(0,(kb-ka)//M+1))


def census(f):
    inherited={(ell,k,a,b,w,v):(lo,hi) for ell,k,a,b,w,reason,n,lo,hi,v in rows(8)
               if reason=='retained'} if f==7 else {}
    counts=Counter(); top=[]; max_direct=Counter(); sums=Counter(); big=Counter()
    delta=Counter(); maxdelta=0
    for row in rows(f):
        ell,k,a,b,w,reason,n,lo,hi,v=row
        counts[reason]+=1
        sums[reason]+=n
        if n>200:
            big[reason]+=1
        # Track large windows that could matter more than case counts.
        if n:
            max_direct[reason]=max(max_direct[reason],n)
        if reason=='retained':
            if n>200:
                top.append((n,ell,k,a,b,w))
            if f==7:
                nd=delta_width(row,inherited)
                if nd is not None:
                    delta['nonempty_base_intervals']+=1
                    delta['wide_more_than_200']+=int(nd>200)
                    delta['direct_trials']+=nd
                    maxdelta=max(maxdelta,nd)
    result=dict(f=f,counts=dict(counts),wide_more_than_200=dict(big),
                direct_trials_if_no_accelerator={k:str(v) for k,v in sums.items()},
                largest_direct_min={k:str(v) for k,v in max_direct.items()},
                hardest_retained=[[str(n),ell,k,a,b,w] for n,ell,k,a,b,w in sorted(top,reverse=True)[:10]])
    if f==7:
        result['outside_f8_certified_windows']={**delta,'max_direct_min':maxdelta}
    return result


def main():
    if not __debug__:
        raise SystemExit('proof assertions must be enabled')
    from Priced import pricebank  # imported below only after adding the historical source path
    bank=pricebank(39,20)
    assert [len(group) for group in bank]==[6,0,0]
    assert all(A%r and C%r for group in bank for r,_,_ in group)
    print(json.dumps(dict(bank_records=[len(group) for group in bank],bank_records_in_A_or_C=0)),flush=True)
    # In the still-live H=3, 3-high branch the only nonfixed high
    # ordinary owner is 3. Its exact flow is at most one, not four.
    assert X*A*C*3**1861<=B<X*A*C*3**1862
    assert next(d for d in range(1,S) if pow(3,d,S)==1)==807
    assert (3**807-1)%S==0 and (3**807-1)%S**2!=0
    assert 1862<S
    assert pow(3,15,P)!=1 # order even, so the even-power row does not supply 31
    Y3=P**268*S**100
    scale=10_000*538**3
    assert A >= scale and C*scale<=A*(10_000*206**3)
    assert scale*S**(3*29)<=A and (10_000*206**3)*S**(3*26)<=C
    # Combining at most three weighted internal S-owner caps and the Euler
    # mass excludes the common-three-source pattern throughout 1<=j<=29.
    assert scale*Y3>A*((C+1)//2)
    assert scale*Y3>A*S**29
    keep=[100-(29*a+26*(3-a)) for a in range(4)]
    assert keep==[22,19,16,13] and 100-29-2*29==13
    print(json.dumps(dict(three_high_third_base_3_s_return_max=1,
                          minimum_j_for_three_internal_squares_by_A_count=keep)),flush=True)
    expected={8: (126454,26041,22821,10732),7: (127349,30638,23716,14947)}
    fs=[int(x) for x in sys.argv[1:]] if len(sys.argv)>1 else [8,7]
    for f in fs:
        d=census(f)
        if f in expected:
            ct,wide=d['counts'],d['wide_more_than_200']
            assert (sum(ct.values()),sum(wide.values()),ct['retained'],wide['retained'])==expected[f]
            assert (ct['both-new'],ct['cubic'],ct['joint'])==(57894,1183,44556)
        if f==7:
            assert d['outside_f8_certified_windows']==dict(nonempty_base_intervals=23170,
                wide_more_than_200=13730,direct_trials=8_082_726_996_556_731,max_direct_min=27_808_262_319_442)
        print(json.dumps(d,sort_keys=True),flush=True)


if __name__=='__main__':
    main()
