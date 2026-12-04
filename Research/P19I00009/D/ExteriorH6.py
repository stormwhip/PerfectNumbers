"""Emitter-specific linear Euler projection on exact f2/h6/a16/p16/v137=6."""
from fractions import Fraction
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
import argparse,gzip,hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Survey import R,state
from Linear import strip
sys.path.insert(0,str(R.HERE/'Paired'))
import BanCost as K

A=43534329360652033; P=187304926621; S=R.SECOND[2]; T=R.T; B=R.B
ROWS={19:30,T:2,S:6,A:16,P:16,137:6}; TARGETS=(S,A,P,T); HINTS=(8933,745603139)


def authenticate():
    pheight=ROWS[P]; i=ROWS[137]; assert (pheight,i) in {(16,6),(18,4),(18,6)}
    paired=R.HERE/'Paired'; expected=json.loads((paired/'ColdSupplement.json').read_bytes())['sha256']
    a,b=(f'KGe16x{pheight}Partial.json.gz','End16.json.gz'); raw={p:(paired/p).read_bytes() for p in (a,b)}
    assert all(hashlib.sha256(z).hexdigest()==expected[p] for p,z in raw.items())
    prior=json.loads(gzip.decompress(raw[a]))['proof']; end=json.loads(gzip.decompress(raw[b]))['rows']
    assert prior[:3]==['s',137,'I'] and prior[3][str(i)]==['?'] and f'KGe16x{pheight}I{i}' not in end
    fixed=(8933,745603139) if i==6 else (11,101,319411)
    assert all(K.T.O.owner_registry()(r) for r in ROWS.keys()|set(fixed))
    assert prod(fixed)==R.C.sigma(137,i)
    return fixed


def column_data(costs, X, out, D, admissible):
    ext=B//(X*D); cols={}; lows={}
    for r in sorted(costs):
        v=R.C.valuation(D,r); assert v>0
        c=[]
        for e in range(v+v%2,v+ext.bit_length()+1,2):
            extra=r**(e-v)
            if extra>ext:break
            z=admissible(r,e,TARGETS,(),ROWS,out)
            if z is None:continue
            sig=R.C.sigma(r,e); u=tuple(R.C.valuation(sig,t) for t in TARGETS)
            C=strip(sig,ROWS.keys()|costs.keys()); C//=gcd(C,D)
            c.append((u,extra,C,z))
        assert c and min(z for u,x,C,z in c)==costs[r]
        cols[r]=c; lows[r]=min(x for u,x,C,z in c)
    return cols,lows


def internal_possible(Z,M,k,q0,hi,scan=512):
    # All prime factors of this peeled Phi_k block equal 1 mod 2*k:
    # k is prime, k does not divide Z, and each order is exactly k.
    assert k in (3,7,17,19,23) and Z%k and gcd(2*k,M)==1
    mod=2*k*M
    # cofactor c=-Z mod M and c=1 mod 2*k (including c=1).
    z=(-Z)%M; residue=z+M*((1-z)*pow(M,-1,2*k)%(2*k))
    lower=(Z+hi-1)//hi; upper=Z//q0
    first=lower+(residue-lower)%mod
    if first>upper:return False,0
    qmod=4*k*M
    # q=-1 mod M, q=1 mod 4*k: q is 1 mod both 4 and k.
    z=(-1)%M; qr=z+M*((1-z)*pow(M,-1,4*k)%(4*k))
    qfirst=q0+(qr-q0)%qmod
    if qfirst>hi:return False,0
    nq=(hi-qfirst)//qmod+1; nc=(upper-first)//mod+1
    if min(nq,nc)>scan:return True,0
    qs=range(qfirst,hi+1,qmod) if nq<=nc else (Z//c for c in range(first,upper+1,mod) if Z%c==0)
    for q in qs:
        if Z%q==0 and q%qmod==qr and q0<=q<=hi and pow(2,q-1,q)==1:return True,min(nq,nc)
    return False,min(nq,nc)


def upper_windows(hints, *, parity_enabled=True, admissible=K.admissible_ratio):
    X,out,D=state(ROWS); assert all(D%r==0 and K.T.O.owner_registry()(r) for r in hints)
    prev=K.T.ratio; K.T.ratio=admissible
    try: raw,ref,costs,_,gaps=K.T.cost(ROWS,TARGETS,hints=hints,details=True)
    finally: K.T.ratio=prev
    lows_cols,lows=column_data(costs,X,out,D,admissible)
    D0=strip(D,costs); E=prod(lows.values()); ext=B//(X*D)
    anonymous_budget=B//(X*(D//D0)*E)
    Y=prod(t**g for t,g in zip(TARGETS,gaps)); top=max([1,*costs.values()]); cutoff=raw/B
    assert cutoff>1
    opts=[tuple(t**j for j in range(g+1)) for t,g in zip(TARGETS,gaps)]
    old={};new={}; internal={}; old_internal=0; tests=0
    blocks=[strip(R.C.sigma(r,e),ROWS.keys()|costs.keys()) for r,e in ROWS.items()]
    assert prod(blocks)==D0
    assert all(gcd(a,b)==1 for i,a in enumerate(blocks) for b in blocks[i+1:])
    # Emitter W is a power of one prime, so it overlaps at most one block;
    # exterior q has no overlap. Retain all other blocks. Each nonsquare
    # anonymous block requires an odd-valuation ordinary factor because
    # all these anonymous bases are ordinary here.
    # No parity top-up for the potential emitter's own block is pre-spent.
    nonsquare=[Z for Z in blocks if isqrt(Z)**2!=Z]
    def least_odd_factor(Z):
        for d in range(3,1001,2):
            if R.C.valuation(Z,d)%2:return d
        return 1001
    # As all even/odd decisions here are only lower bounds, testing extra
    # composite d can make the reserve smaller but cannot overstate it.
    parity={Z:least_odd_factor(Z) for Z in nonsquare} if parity_enabled else {}
    overlap_reserve=min((D0//Z)*prod(v for C,v in parity.items() if C!=Z) for Z in blocks)
    anonymous_budget//=overlap_reserve
    for ix in product(*(range(g+1) for g in gaps)):
        M=prod(ls[i] for ls,i in zip(opts,ix)); q0=max(3,2*M-1)
        solo=int(M*M/cutoff)
        if solo<q0:continue
        old_internal+=sum(q0*((-Z)%M or M)<=Z for Z in (R.C.sigma(r,e) for r,e in ROWS.items()))
        for (r,e),Z in zip(ROWS.items(),blocks):
            if Z==1:continue
            assert e+1 in (3,7,17,19,23)
            yes,count=internal_possible(Z,M,e+1,q0,min(solo,Z)) if min(solo,Z)>=q0 else (False,0)
            tests+=count
            if yes:internal.setdefault(ix,[]).append(r)
        hi=min(ext,solo,isqrt(int(3*M*Y*top/(2*cutoff))))
        if hi<q0:continue
        def window(H, trim):
            a=max(1,(q0+2*M)//(2*M)); a+=a%2==0
            b=(H+1)//(2*M); b-=b%2==0
            if trim:
                while a<=b and gcd(a,prod(TARGETS))>1:a+=2
                while a<=b and gcd(b,prod(TARGETS))>1:b-=2
            return (a,b) if a<=b else None
        ow=window(hi,False)
        if not ow:continue
        old[ix]=ow
        maxq=0
        if ext//E>=q0:
            lo_H=(2*q0*q0*cutoff)/(3*M*M)
            hi_H=(3*anonymous_budget-1)//(2*q0*q0)
            choices=[ls[:g-i+1] for ls,g,i in zip(opts,gaps,ix)]
            if lo_H<=min(Y//M,hi_H):
                for vals in product(*choices):
                    H=prod(vals)
                    if lo_H<=H<=hi_H:
                        q=isqrt(min((3*anonymous_budget-1)//(2*H),int(3*M*M*H/(2*cutoff))))
                        maxq=max(maxq,min(q,ext//E,solo))
        for r,cs in lows_cols.items():
            other=E//lows[r]
            for u,extra,C,z in cs:
                if any(i+j>g for i,j,g in zip(u,ix,gaps)) or ext//(other*extra)<q0:continue
                q=min(solo,ext//(other*extra),int(M*M*costs[r]/(cutoff*z)),C//((-C)%M or M))
                maxq=max(maxq,q)
        if (w:=window(min(hi,maxq),True)):new[ix]=w
    internal={ix:ls for ix,ls in internal.items() if ls}
    return old,new,internal,gaps,costs,raw,ref,old_internal,tests


def main():
    assert __debug__; sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--extra',nargs='*',type=int,default=[]);p.add_argument('--windows',action='store_true'); p.add_argument('--no-parity',action='store_true'); p.add_argument('--ph',type=int,default=16); p.add_argument('--i',type=int,default=6); args=p.parse_args()
    ROWS[P]=args.ph; ROWS[137]=args.i
    hs=authenticate(); old,new,inter,gaps,costs,raw,ref,old_inter,tests=upper_windows(hs+tuple(args.extra),parity_enabled=not args.no_parity)
    primary=args.ph==16 and args.i==6 and not args.extra
    if primary:assert len(old)==1288
    surv=[]; order_excluded=[]; tested=0
    fixed_X,_,fixed_D=state(ROWS)
    for ix,(a,b) in new.items():
        M=prod(t**j for t,j in zip(TARGETS,ix))
        assert b-a<100_000
        for k in range(a,b+1,2):
            tested+=1
            q=2*M*k-1
            if gcd(k,prod(TARGETS))>1 or any(pow(c,q-1,q)!=1 for c in (2,3,5,7,11,13,17,19,23)):continue
            if fixed_D%q==0:continue  # This loop is only for exterior Euler.
            L=3
            while 3**(L-1)*fixed_X*q<=B:L+=2
            if q>L and all((q-1)%d!=0 for d in range(3,L,2)):
                order_excluded.append([list(ix),k,str(q),L]); continue
            surv.append([list(ix),k,str(q)])
    if primary:
        assert not inter and not surv and old_inter==0 and len(new)==(37 if args.no_parity else 20)
        assert len(order_excluded)==(2 if args.no_parity else 0)
    if args.ph==18 and not args.extra and not args.no_parity:
        assert len(old)=={4:794,6:636}[args.i] and not inter and not new
    print(json.dumps(dict(scope=[2,6,16,P,args.ph,137,args.i],gaps=gaps,owners=list(costs), old=len(old), remaining=len(new),
                          shrinks=sum(new[z]!=old[z] for z in new), old_internals=old_inter, internals=sum(map(len,inter.values())), exact_tests_upper=tests,
                          high_floor=len(str(int(raw/ref)))-1, windows=[[list(z),str(a),str(b)] for z,(a,b) in new.items()] if args.windows else [],
                          tested=tested,order_excluded=order_excluded,surv=surv,closed=not surv and not inter and raw/ref>B,
                          internal_vectors=[[list(z),str(r)] for z,rs in inter.items() for r in rs] if args.windows else [])))

if __name__=='__main__': main()
