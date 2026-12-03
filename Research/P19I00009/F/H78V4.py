"""Transfer B's h78 operator to exact owner height four, followed by lifted roots."""
from fractions import Fraction
from functools import cache
from itertools import product
from math import gcd, prod
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
P = 854308671269
FACTORS = (11,181,241,1151,405041871821,2381199103376877204150795161)


def check(B, *, replay_parent=True):
    assert __debug__
    sys.path.insert(0,str(B))
    from Domain import E,O,R,registry,seed
    import Emitter78 as C
    from BigPrime import PrimeRegistry
    from PairedPrice import root
    from LargeOrder import lift
    from PriceGraft78 import verify
    T,S=R.T,R.SECOND[12]
    r=registry()
    db=json.loads((HERE/'H78V4Registry.json').read_bytes())
    assert db['schema']=='V22ECPP1' and set(db['ecpp'])=={str(FACTORS[-1])}
    chain=PrimeRegistry(db['ecpp'])
    @cache
    def reg(p):
        return (str(p) in db['ecpp'] and chain(p)) or r(p)
    if replay_parent:
        prior=verify(json.loads((B/'Packets/H78PriceGraft.json').read_bytes()))
        assert ((P,4),) in prior['open_prefixes']
    O.owner_registry=lambda:reg
    C.HINTS=tuple(set(C.HINTS)|set(FACTORS))
    rows={**seed(78),P:4}
    X,out,D=E.state(rows)
    assert all(reg(p) for p in (*rows,*FACTORS,13,79))
    assert prod(FACTORS)==R.C.sigma(P,4) and all(D%p==0 for p in FACTORS)
    z=C.profile(rows,'exterior')
    assert not z['fixed_euler'] and z['coprime'] and z['gaps']==[11,77]
    assert z['unnamed_nonlinear_closed'] and not z['named_euler_survivors'] and not z['interior_coordinates']
    assert z['named_coordinates']==z['free_pairs']==0
    key=str((T,13)); assert z['block_pairs']=={key:579,str((S,79)):0}
    assert z['single_representative']=={key:579}
    vp=R.C.valuation
    g,k=z['gaps']; ts=T,S
    cap=R.B//X; ext=cap//D
    owners={p:vp(D,p) for p in set(O.primes(3000))|set(C.HINTS) if D%p==0}
    assert all(reg(p) for p in owners)
    books={}; tops={}
    for p,c in owners.items():
        values=[]; extras=[]
        for a in range(c+c%2,cap.bit_length()+1,2):
            extra=p**(a-c)
            if extra>ext:break
            f=R.C.sigma(p,a)
            if any(vp(f,w)+vp(out,w)>h for w,h in rows.items()):continue
            values.append(Fraction(p**a,prod(w**vp(f,w) for w in ts)**2)); extras.append(extra)
        assert values
        books[p]=min(values); tops[p]=min(extras)
    D0=D//prod(p**c for p,c in owners.items())
    Z=R.C.sigma(T,12); W=R.C.sigma(S,78)
    for p in set(rows)|owners.keys():
        Z//=p**vp(Z,p); W//=p**vp(W,p)
    assert Z*W==D0 and gcd(Z,W)==1 and Z%13 and W%79
    assert C.parity_floor(W)==z['parity'][1]
    U=R.B//(X*(D//D0)*prod(tops.values())*W*z['parity'][1])
    qcap=R.B//(X*D*prod(tops.values())*prod(z['parity']))
    losses=C.losses(T,S,g,k,cap,tuple(set(rows)|owners.keys()),False)[0]
    raw=Fraction(X*(T**g*S**k)**2*prod(books.values()),losses)
    shapes=exponents=0
    minrough=next((r for r in range(27,100001,26) if Z%r==0),100001)
    counts={'crt_classes':0,'interval_classes':0,'nondivisors':0}; pending=[]

    @cache
    def residues(p,b,a):
        if b==0:return (0,)
        assert p>a+1
        return tuple(r for d in range(3,a+2,2) if (a+1)%d==0 and (p-1)%d==0 for r in lift(p,d,b))

    for j,v in product(range(g+1),range(k+1)):
        M=T**j*S**v; q0=max(5,2*M-1)
        if q0>qcap or q0>int(R.B*M*M/raw):continue
        low=Fraction(2*q0*q0)*raw/(3*R.B*M*M)
        for i,u in product(range(g-j+1),range(k-v+1)):
            H=T**i*S**u
            if H<low or 2*q0*q0*H>=3*U:continue
            shapes+=1
            # The emitter r divides Z. Because r^a>2qH/3>Z, its
            # valuation a exceeds the prepaid valuation in Z. Pay Z and
            # one extra r; this makes r smaller than the full CRT modulus H.
            assert 2*q0*H>3*Z and 0<U//q0//Z<H
            hi_input=U//q0; hi_r=hi_input//Z
            for a in range(2,hi_input.bit_length()+1,2):
                if minrough**a>hi_input:break
                lo=max(minrough,root((2*q0*H)//3,a)+1)
                hi=min(hi_r,root(hi_input,a))
                if lo>hi:continue
                assert hi<H
                exponents+=1
                A0,B0=T**i,S**u
                ra,rb=residues(T,i,a),residues(S,u,a)
                inv=pow(A0,-1,B0) if B0>1 else 0
                for x,y in product(ra,rb):
                    r0=x+A0*((y-x)*inv%B0) if B0>1 else x
                    counts['crt_classes']+=1
                    if not lo<=r0<=hi or r0%26!=1:continue
                    counts['interval_classes']+=1
                    if Z%r0:counts['nondivisors']+=1
                    else:pending.append([j,v,i,u,a,str(r0)])
    assert shapes==579
    return {'scope':[12,78,P,4], 'closed':not pending, 'profile':z,
            'tested_shapes':shapes,'exponent_boxes':exponents, **counts,'pending':pending}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--b-root',type=Path,default=HERE.parent/'B')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--local-only',action='store_true',help='prove the exact branch only; caller must bind the parent cover')
    args=parser.parse_args()
    ans=check(args.b_root.resolve(),replay_parent=not args.local_only)
    if args.check:assert ans['closed']
    print(json.dumps(ans,indent=2))
