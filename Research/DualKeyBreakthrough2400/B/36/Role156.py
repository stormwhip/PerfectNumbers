"""Directional residue cuts + emitter refund and supply split across two actual blocks."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Joint156 import *

def cap_internal(block,idx,t,o1,c):
    # subgroup of odd-order residues equals roots of x^o1 =1 mod t^L, include identity as safe superset (also for exact order 1).
    ords=[o for o in divisors(o1) if o>1];Rhi=max(blk for _,_,blk in blocks)
    for l in range(1,156 if t==p else 46):
        m=t**l;M=2*idx*m
        if M**(c+1)<=block:continue
        good=True
        for o in ords:
            # If bare minimum exponent already exceeds budget for all internal roots, order impossible.
            if (r0.bit_length()-1)*(o-1)>=B.bit_length() or r0**(o-1)>B:continue
            for x in root_levels(t,o,l)[-1][-1]:
                z=x+m*((1-x)*pow(m,-1,2*idx)%(2*idx)); k=block*pow(z,-c,M)%M
                if z**c*k<=block:good=False;break
            if not good:break
        if good:return l
    return 156 if t==p else 46

def solve(outer=False):
    l0=json.loads((H/'Joint156.json').read_bytes());e0=A.enum(p,t,155,45,2,6);loss={}
    for z,k,u,v in e0:
        rr=isqrt(z);rr=rr if rr*rr==z else z
        if rr in fix:continue
        mass=z**k
        if X*D*(mass//gcd(D,mass))>B:continue
        loss[z]=max(loss.get(z,F(1)),F(p**(2*u)*t**(6*v),mass))
    V=X*p**310*t**270/prod(loss.values(),start=F(1));a,b=V.numerator,V.denominator
    caps={};
    for center,idx,z in blocks:
        # Ignore large orders, which cannot occur under bare budget. Euler not part of this cut: emitting row is ordinary.
        for q in (p,t):
            o1=q-1
            while o1%2==0:o1//=2
            for c in (1,2):caps[center,q,c]=cap_internal(z,idx,q,o1,c)
    print('role caps',caps,flush=True);assert r0**(3*p-1)>B and t>B.bit_length()+1
    def incoming_possible(i,j,q,center,idx,Z):
        # exterior Euler fixed; ordinary emitter z supplies u,v. X D q already divides N, other block's odd-support premium r0 is disjoint.
        # Accumulate baseline non-linear income excluding selected emitter and exact linear q. c>1 reduces internal sqrt bound.
        tar=p**(2*i)*t**(6*j);K=X*D*q;out=(center==0);O=r0*r0 if out else r0
        if outer and not out:
            Y=p**i if center==p else t**j; W=center**idx
            if K*r0*Y*q>B*max(W,q)*(W//Y+4):return False
        for u in range(156-i):
            pu=p**u
            if not out and u>=caps[center,p,1]:break
            vlim=45-j if out else min(45-j,caps[center,t,1]-1)
            for v in range(vlim,-1,-1):
                g=pu*t**v;H2=2*q*g
                if 2*a*q*q>3*b*B*tar*pu*t**(5*v):break # even smaller v is more expensive
                if O*K*H2>3*B*Z:continue
                if not out and (u>=caps[center,p,2] or v>=caps[center,t,2]) and (O*K)**2*H2>3*B*B:continue
                return True
        return False
    res=[];inn=[];print('scan',len(l0),flush=True)
    for i,j in l0:
        m=p**i*t**j;tar=p**(2*i)*t**(6*j);q0=2*m-1
        # Reciprocal arguments: ordinary incoming q may not be attributed to a fixed row for external q. Split internal Euler first.
        if not outer and any(inside_euler(q0,m,z) for c,o,z in blocks):res.append((i,j));inn.append((i,j));continue
        q=q0
        for k in range(1,100,2):
            q=2*m*k-1
            if q>=5 and gcd(k,p*t*prod(BAN))==1 and all(q==d or q%d for d in SMALL):break
        if X*D*q*r0*r0>B:continue
        if any(incoming_possible(i,j,q,center,idx,Z) for center,idx,Z in [(0,0,1),*blocks]):res.append((i,j))
    print('remain after source',len(res),'incl internal',len(inn),flush=True);return res
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);outer='--outer' in sys.argv;v=json.loads(json.dumps(solve(outer)));path=H/('Outer156.json' if outer else 'Role156.json');
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(v,separators=(',',':'))+'\n',encoding='utf8')
    else:assert v==json.loads(path.read_bytes())
