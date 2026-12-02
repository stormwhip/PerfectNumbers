"""All Euler locations for the row (30,22,162); no factorisation of the three anonymous blocks."""
from pathlib import Path
from fractions import Fraction
from functools import cache
from math import gcd,prod,lcm
import json,sys,time
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'StudyDec02/Main18'));import CheckHigher as C
if not __debug__:raise RuntimeError('assertions required')
sys.set_int_max_str_digits(0);V=C.V;T,Z=C.Q;A=461;B=V.B

def ordinary28():
    # Independent checker for loss=1 on the two large axes; p>5099 excludes LTE bonus.
    for o in [0,*C.divisors(0)]:
        for u in [0,*C.divisors(1)]:
            if not(o or u):continue
            L=lcm(o or 1,u or 1);a=L-1
            if L%2==0 or L>5099:continue
            target=(T**58 if o else 1)*(Z**588 if u else 1)
            if 3**a>=target:continue
            cap=C.strict_root(target,a)
            for m,rs in (C.lifted(0,o,cap) if o else [(1,[0])]):
                for n,ss in (C.lifted(1,u,cap) if u else [(1,[0])]):
                    cut=C.strict_root(m**2*n**28,a);assert cut<m*n
                    for r in rs:
                        for s in ss:
                            if r>cut or s>cut:continue
                            z=r+m*((s-r)*pow(m,-1,n)%n) if n>1 else r
                            assert z>cut or z<3 or z%2==0 or z in (11,T,Z,19,7) or pow(2,z-1,z)!=1

def small(axis,depth):
    assert axis==461 and V.PrimeCheck.prime64(axis) and 3**459>axis**4 and 3**5099>B
    # If 461 | a+1 it occurs only once: a+1<5100<461². At order 1, LTE gives precisely that one unit.
    # At nontrivial order o, LTE separates v461(z^o-1) from v461((a+1)/o). If the latter is positive,
    # a>=461*o-1, leaving >=459 exponent units beyond o-1 to pay 461^4 without double charging.
    losses={}
    for o in (5,23,115):
        e=o-1;assert sorted(x for x in range(2,461) if 460%x==0 and x%2)==[5,23,115] and e>=4 and 461*o-1-e>=459
        roots=[z for z in range(1,461) if pow(z,o,461)==1 and all(pow(z,k,461)!=1 for k in range(1,o) if o%k==0)];m=461
        for _ in range(depth):
            cut=C.strict_root(m**4,e);assert cut<m
            for z in roots:
                if 3<=z<=cut and z%2 and z not in (11,T,Z,19,7,461) and pow(2,z-1,z)==1:losses[z]=max(losses.get(z,1),Fraction(m**4,z**e))
            nr=[]
            for z in roots:
                h=(pow(z,o,m*461)-1)//m;v=z+m*((-h*pow(o*pow(z,o-1,461),-1,461))%461);assert pow(v,o,m*461)==1;nr.append(v)
            roots=nr;m*=461
    return prod(losses.values(),start=Fraction(1))

def check():
    high=C.check();assert high['floor']>=2400;ordinary28();loss=small(A,161);rs=[(11,18),(T,30),(Z,22),(A,162)];X,D,_,_,bad=V.state(rs);assert not bad;S=prod(V.sigma(q,e) for q,e in rs);assert [e-V.value(S,q) for q,e in rs[1:]]==[29,21,161];assert V.sigma(Z,22)%A==0
    blocks=[v for q,e in rs if (v:=V.strip(V.sigma(q,e),X))>1];assert prod(blocks)==D
    def exterior(m,Q):return all(Q*((-b)%m)>b for b in blocks)
    remain=[];floors=[]
    for i in range(30):
        for j in range(22):
            m=T**i*Z**j;Q=max(5,2*m-1);w=max(X*Q*T**(2*(29-i))*Z**(28*(21-j)),X*D*(Q if exterior(m,Q) else 1));
            if w>B:floors.append(V.floor10(w));continue
            remain.append((i,j))
            for k in range(162):
                n=m*A**k;E=max(5,2*n-1);w=max(w,X*D*(E if exterior(n,E) else 1),X*E*A**(4*(161-k))*loss.denominator//loss.numerator,X*E*T**(2*(29-i))*Z**(28*(21-j)));assert w>B,(i,j,k,V.floor10(w));floors.append(V.floor10(w))
    return dict(rows=rs,whole_cell=True,alpha1_min_floor=min(floors),alpha_ge5_floor=high['floor'],third_axis_needed=remain,third_axis_lte_included=True,ordinary461_loss_upper=(loss.numerator+loss.denominator-1)//loss.denominator,block_digits=[len(str(n)) for n in blocks])
if __name__=='__main__':
    t=time.process_time();w=time.monotonic();ans=check();print(json.dumps(dict(**ans,cpu=time.process_time()-t,wall=time.monotonic()-w),indent=2))
