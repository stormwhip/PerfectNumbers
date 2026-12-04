"""Cold replay of the t16 first fiber, including exhaustive owned-forest splits."""
import argparse
import gzip,json,sys
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import gcd,prod
from pathlib import Path
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parents[2]
sys.path[:0]=[str(RESEARCH/x) for x in ('ProofTreeV22','Nov25/Compose','P7I00007/H2Next')]
from BigPrime import certify_ecpp,load_registry,prime64
import Compose as C
from Exhaustive import replay as independent_forest

B=10**2400
Q=109912203092239643840221
R=5521838991802805552462341
U=34948348049384845268749
P=16476979

def verify_branch(e,ue=None):
    satellite=U if e==1 else P
    path=HERE/(f'ExactR{e}.json.gz' if ue is None else f'ExactR{e}{"U" if e==1 else "P"}{ue}.json.gz')
    raw=path.read_bytes()
    d=json.loads(gzip.decompress(raw))
    assert set(d)=={'ec','pock','roots','edges','head','bad'} and not set(d['ec'])&set(d['pock'])
    reg=load_registry(RESEARCH/'Dec04Frontier2400/LowKeys/Registry.json')
    @cache
    def prime(n):
        if n==Q:return reg(n)
        if n<2**64:return prime64(n)
        k=str(n)
        if k in d['ec']:return certify_ecpp(n,d['ec'][k])
        T=1
        seen=set()
        for p,e,a in d['pock'][k]:
            assert p not in seen and 1<p<n and 1<=e<=n.bit_length() and 1<a<n
            assert prime(p) and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
            seen.add(p)
            T*=p**e
        return (n-1)%T==0 and T*T>n
    rows=[(19,18),(Q,16),(R,e)]
    if ue is not None:
        assert e in (1,16) and ue>=2 and ue%2==0
        if e==1:
            assert (R+1)//2%satellite==0
        else:
            assert satellite%4==3 and C.sigma(Q,16)%satellite==0
        rows.append((satellite,ue))
    assert all(prime(p) for p,e in rows) and C.sigma(19,18)==Q
    D0=C.sigma(Q,16)
    assert D0%R==0 and D0%R**2!=0
    roots,edges,bad,head=[d[k] for k in ('roots','edges','bad','head')]
    assert len(set(bad))==len(bad) and set(bad).isdisjoint({19,Q,R,*roots})
    s=C.State(rows,absent=bad)
    assert not s.conflict and tuple(bad)==s.bad and s.fixed_euler==bool(e%2)
    assert all(prime(r) and s.D%r==0 for r in roots)
    def abundance(p,e): return Fraction(C.sigma(p,e),p**e)
    def mina(p,e):return min(e+e%2,e+(1-e)%4) if not s.fixed_euler and p%4==1 else e+e%2
    a=prod(abundance(p,e) for p,e in rows)*prod(abundance(p,mina(p,C.valuation(s.D,p))) for p in roots)
    assert all(prime(z) and a*abundance(z,mina(z,1))>2 for z in bad)
    C.validate_forest(s,roots,edges,head,prime)
    owners=dict(edges)
    assert len(owners)==len(edges) and len(roots)==len(set(roots)) and set(roots).isdisjoint(owners)
    for p in set(roots)|set(owners):
        assert p not in {2,*bad,*s.rows} and prime(p) and (p in roots or s.D%p!=0)
        seen=set()
        while p not in roots:
            assert p not in seen
            seen.add(p)
            p=owners[p]
    one,_=C.Forest(s,roots,edges,head).lower()
    # The generic independent recurrence can spend an additional Euler slot
    # only by weakening the bound. For odd fixed e use the matching all-even
    # version from the independent small-fiber checker instead.
    if s.fixed_euler:
        from importlib.util import spec_from_file_location,module_from_spec
        spec=spec_from_file_location('_small_t16',HERE.parents[1]/'Small/Replay.py')
        small=module_from_spec(spec)
        spec.loader.exec_module(small)
        two=small.independent_forest(s,roots,edges)
    else:
        two=independent_forest(SimpleNamespace(rows=s.rows,X=s.X,D=s.D,bad=s.bad),roots,edges)
    assert one>B and two>B
    scope={'exact_r_valuation':e,'r':R}
    if ue is not None:
        scope.update({'exact_u_valuation':ue,'u':satellite} if e==1 else {'exact_p_valuation':ue,'p':satellite})
    print(json.dumps({'t':16,'scope':scope,'PROVED':True,'whole_fiber':False,
                      'roots':len(roots),'edges':len(edges),'bans':bad,'compose_bits':one.bit_length(),
                      'sha256':sha256(raw).hexdigest(),'independent_gt_B':True}),flush=True)


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',type=int)
    parser.add_argument('--satellite', type=int, help='one exact U/P child, requires --only 1/16')
    args=parser.parse_args()
    only=args.only
    assert args.satellite is None or only in (1,16)
    D0=C.sigma(Q,16)
    X0=19**18*Q**16
    live=[]
    e=1
    while X0*R**e<=B:
        if e%2==0 or R%4==e%4==1:
            x=X0*R**e
            S=Q*D0*C.sigma(R,e)//(1+e%2)
            if x*(S//gcd(S,x))<=B and all(S%p**(a+1)!=0 for p,a in ((19,18),(Q,16),(R,e))):
                live.append(e)
        e+=1
    assert live==[a for a in range(1,34) if a%2==0 or a%4==1]
    if only in (None,1) and not (HERE/'ExactR1.json.gz').exists():
        SX=Q*D0*(R+1)//2
        XX=X0*R
        assert SX%U==0 and SX%U**2!=0 and (R+1)//2%U==0
        sat=[]
        v=2
        while XX*U**v<=B:
            x=XX*U**v
            s=SX*C.sigma(U,v)
            if x*(s//gcd(s,x))<=B and all(s%p**(a+1)!=0 for p,a in ((19,18),(Q,16),(R,1),(U,v))):
                sat.append(v)
            v+=2
        assert sat==list(range(2,37,2)) and v==88
        z=[]
        for a in sat:
            if args.satellite not in (None,a):continue
            if (HERE/f'ExactR1U{a}.json.gz').exists():
                verify_branch(1,a)
                z.append(a)
        if args.satellite is not None:
            assert z==[args.satellite]
            return
        print(json.dumps({'t':16,'exact_r_valuation':1,'closed_u_valuations':z,
                          'residual_u_valuations':sorted(set(sat)-set(z))}),flush=True)
        if z==sat:
            if only==1:
                print(json.dumps({'t':16,'exact_r_valuation':1,'PROVED':True,'whole_fiber':False}))
                return
            closed=[1]
        else:
            assert only!=1
            closed=[]
    else:
        closed=[]
    if only in (None,16) and not (HERE/'ExactR16.json.gz').exists():
        SX=Q*D0*C.sigma(R,16)
        XX=X0*R**16
        assert D0%P==0 and SX%P**2!=0 and P%4==3 and prime64(P)
        sat=[]
        v=2
        while XX*P**v<=B:
            x=XX*P**v
            s=SX*C.sigma(P,v)
            if x*(s//gcd(s,x))<=B and all(s%p**(a+1)!=0 for p,a in ((19,18),(Q,16),(R,16),(P,v))):
                sat.append(v)
            v+=2
        assert sat==list(range(2,61,2))
        z=[]
        for a in sat:
            if args.satellite not in (None,a):continue
            if (HERE/f'ExactR16P{a}.json.gz').exists():
                verify_branch(16,a)
                z.append(a)
        if args.satellite is not None:
            assert z==[args.satellite]
            return
        print(json.dumps({'t':16,'exact_r_valuation':16,'closed_p_valuations':z,
                          'residual_p_valuations':sorted(set(sat)-set(z))}),flush=True)
        if z==sat:
            if only==16:
                print(json.dumps({'t':16,'exact_r_valuation':16,'PROVED':True,'whole_fiber':False}))
                return
            closed.append(16)
        else:
            assert only!=16
    for a in live:
        if only not in (None,a):continue
        if (HERE/f'ExactR{a}.json.gz').exists():
            verify_branch(a)
            closed.append(a)
    if only is not None:
        assert closed==[only]
    else:
        residual=sorted(set(live)-set(closed))
        print(json.dumps({'t':16,'PROVED':not residual,'whole_fiber':not residual,
                          'first_naked_tail':e,'closed_r_valuations':sorted(closed),
                          'residual_exact_r_valuations':residual}))

if __name__=='__main__':main()
