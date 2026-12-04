"""T/3 price with complete named receivers and checked anonymous 3-rebates."""
from fractions import Fraction
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Lead'))
import H1JointPrice as P
from H1F18 import run as parent


FACTORS={48:(491,1093,4019,8233,131713,51157),52:(107,24169,3747607031112307667),
         58:(14425532687,489769993189671059),60:(603901,105293313660391861035901),66:()}


@cache
def scope_data():
    p=parent()
    assert p==json.loads((HERE.parents[1]/'H1F18Receipt.json').read_bytes())
    return p


@cache
def small_data():
    ps=P.sieve(P.CAP)
    return ps,P.tree(ps)


@cache
def prime(q):
    reg=P.O.owner_registry()
    witnesses={105293313660391861035901:(419460012167869,),
               2047572230657338751575051:(345835715784134977,),
               140194179307171898833699259:(22223351,346453,13568242433),
               172827552198815888791:(978594469,810091),
               177635683940025046467781066894531:(332207361361,42272797713043),
               227376585863531112677002031251:(449,7603,519499,379,127,43)}
    if q not in witnesses:return reg(q)
    factors=witnesses[q]; F=prod(factors); a=2
    return (len(factors)==len(set(factors)) and all(reg(r) for r in factors) and F*F>q and (q-1)%F==0
            and pow(a,q-1,q)==1 and all(gcd(pow(a,(q-1)//r,q)-1,q)==1 for r in factors))


def run(h=66, es=None, extra_by_e=None, *, cutoff=1601, combine=None):
    assert __debug__
    if es is None:
        from H1Ordinary5 import run as five
        row,=five([h])
        assert row['scope']==[18,1,h] and row['owner']==5
        es=row['open']
    assert len(es)==len(set(es))
    par=scope_data()
    assert par['scope']==[18,1] and h in par['v3_open'] and h in FACTORS
    assert not FACTORS[h] or prod(FACTORS[h])==P.R.C.sigma(3,h)
    assert all(prime(q) for q in FACTORS[h])
    bans=tuple(par['conditional_bans'])
    assert bans==(7,11,13,31,43)
    B=P.B; CAP=P.CAP; L=cutoff; T=P.T
    assert 1<L<=CAP and L**4<=T
    ps,rt=small_data()
    results=[]
    for e in es:
        fixed={**P.F,3:h,5:e}
        P._proof_inputs(fixed,bans,L,4)
        X, Y, D=P.state(fixed)
        extra=(*FACTORS[h],*{10:(12207031,),12:(305175781,)}.get(e,()),*(extra_by_e or {}).get(e,()))
        known=tuple(sorted(set(P.divisors(D,rt))|set(extra)))
        assert all(prime(q) and D%q==0 and q not in fixed for q in known)
        assert not any(D%q==0 for q in bans)
        G={q:u-P.val(Y,q) for q,u in fixed.items()}
        J,A=G[T],G[3]
        norm=lambda m,j,a:Fraction(m*m,T**(4*j)*L**(4*a))
        parity={q:(lambda x:x+x%2)(P.val(D,q)) for q in known}
        rough=P.strip(D,known)
        blocks=P.components([P.strip(b,(2,*fixed,*known)) for q,u in fixed.items() for b in P.cyclo(q,u+1)])
        assert gcd(rough,rt[0])==1 and prod(blocks)==rough
        debt=sum(isqrt(b)**2!=b for b in blocks)
        rough*= (CAP+1)**debt
        U=B//(X*prod(q**u for q,u in parity.items())*rough)
        if not U:
            results.append(dict(v5=e,closed=True,reason='mass'))
            continue
        gaps={q:g for q,g in G.items() if q not in (T,3)}
        ms=tuple(q**(a+1) for q,a in gaps.items())
        floor=Fraction(X*X*T**(4*J)*L**(4*A))
        columns=[]
        for q,u in parity.items():
            m=q**u
            room=U*m; col={}
            while m<=room:
                j,a=P.return_t(q,u),P.return_3(q,u)
                if j<=J and a<=A:
                    d=q-1
                    sigmod=lambda n:((pow(q,u+1,n*d)-1)%(n*d))//d
                    zz=tuple(sigmod(n) for n in ms)
                    if all(zz) and all(sigmod(n) for n in bans):
                        v=(j,a,*(P.val(z,p) for z,p in zip(zz,gaps)))
                        col.setdefault(v,m)
                u+=2;m*=q*q
            columns.append(col)
        caps=(J,A,*gaps.values())
        # At a fixed vector every common denominator is identical, so
        # compare exact positive integers in each state; normalize once.
        dp={(0,)*len(caps):1}
        for col in columns:
            nex={}
            for v,w in dp.items():
                for vv,ww in col.items():
                    s=tuple(i+j for i,j in zip(v,vv))
                    if any(i>j for i,j in zip(s,caps)):continue
                    cost=w*ww
                    if s not in nex or cost<nex[s]:nex[s]=cost
            dp=nex
        if not dp:
            results.append(dict(v5=e,closed=True,reason='empty_dp'))
            continue
        named={v:norm(z,v[0],v[1]) for v,z in dp.items()}
        if combine is not None:
            floor*=combine(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named)
            results.append(dict(v5=e,closed=floor>B*B,lower_floor=(len(str(floor.numerator//floor.denominator))-1)//2,
                                known=known,rough_debt=debt,dp=len(dp)))
            continue
        floor*=min(named.values())
        exceptions=(P.possible_t_bases(P.outer_capacity(),P.D0)|P.square_residues(L,P.outer_capacity(),P.D0)) - fixed.keys() - set(known) - set(bans)
        small=tuple(q for q in ps if q<L and q%3==1 and q not in fixed and q not in known and q not in bans)
        # Rejoin the discounts at a repeated base (only one row belongs to it).
        small_suppressed=0
        for q in exceptions|set(small):
            rebate=Fraction(1)
            if q in exceptions:
                cap=U if gcd(D,q)==1 else B//X
                for c,j,a in P.columns(q,2,cap,gaps,(J,A),bans):
                    if j:rebate=min(rebate,norm(c,j,a))
            if q in small:
                d=q-1
                base=3
                while base<=3**A:
                    u=base-1
                    power=q**u
                    f=norm(power,0,P.val(base,3))
                    assert gcd(D,q)==1
                    if f>=1 or power>U:break
                    sigmod=lambda n:((pow(q,u+1,n*d)-1)%(n*d))//d
                    if all(sigmod(n) for n in (*ms,*bans)):rebate=min(rebate,f)
                    else:small_suppressed+=1
                    base*=3
            floor*=rebate
        results.append(dict(v5=e,closed=floor>B*B,lower_floor=(len(str(floor.numerator//floor.denominator))-1)//2,
                            known=known,rough_debt=debt,dp=len(dp),small_suppressed=small_suppressed))
    return json.loads(json.dumps(dict(scope=[18,1,h],cutoff=L,results=results)))


def receipt(heights=(58,60,66)):
    return [run(h,(6,10,12) if h==66 else None) for h in heights]


if __name__=='__main__':
    heights=[int(x) for x in sys.argv[1:] if x!='--check']
    z=receipt(heights or (58,60,66))
    if '--check' in sys.argv:
        fixture='H1Positive4852Receipt.json' if heights==[48,52] else 'H1Positive66Receipt.json'
        assert z==json.loads((HERE/fixture).read_bytes())
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
