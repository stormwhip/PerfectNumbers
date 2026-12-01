"""Offline supplement, NOT a whole first fiber: (11,16) f52 alpha=1, i=36..51."""
import argparse,hashlib,json,sys
from pathlib import Path
from math import gcd,prod
from subprocess import run,PIPE,STDOUT
from importlib.util import spec_from_file_location,module_from_spec
H=Path(__file__).resolve().parent
spec=spec_from_file_location('CrossKeysVerify',H/'Verify.py'); V=module_from_spec(spec);spec.loader.exec_module(V)

def main():
    if not __debug__: raise SystemExit('cannot use -O')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    V.bind(a.repo.resolve()); C=V.C
    folder=a.repo/'Research/AstraFinalAfternoon2400/Overnight1116'; raw=(folder/'Certificate11X16.json').read_bytes()
    r=run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(folder/'Verify11X16.py'),'--quiet'],stdout=PIPE,stderr=STDOUT,text=True,encoding='utf8',timeout=300)
    assert r.returncode==0,r.stdout[-3000:]
    z=json.loads(raw)['price_ibranch']['52']; assert z['d']==51 and z['alpha1_closed_i']==list(range(12)) and z['alpha1_open_i']==list(range(12,52)) and z['alpha_ge5_closed_i']==list(range(52))
    t=V.PIVOTS[11,16]; rs=[38903,987391]; rows=[(11,16),(t,52)]; assert all(V.PrimeCheck.prime64(x) for x in [11,t,*rs]); assert V.sigma(11,16)==t
    X,D,h,_,bad=V.state(rows); A=V.sigma(t,52); st=C.State(rows); assert D==A and not h and not bad and st.X==X and st.D==D
    C.validate_forest(st,rs,[],64,V.PrimeCheck.prime64); L=C.Forest(st,rs,[],64).lower()[0]; assert L==V.independent_leaf(rows,rs,64)
    vals={}
    for i in range(36,52):
        m=t**i; Q=2*m-1
        # Euler e is absent from X and D (the latter by the quotient test).
        # Also e>z and e>sigma(z,k_min) at each ordinary root. At higher
        # k the proof uses only z^k (with no outbound charge), avoiding
        # any double charge of e through those unknown divisor sums.
        assert Q>max(rs) and Q*((-A)%m)>A
        prices=[]
        for zr in rs:
            assert zr%4==3 and V.value(D,zr)==1
            k=next(k for k in range(2,20,2) if gcd(V.sigma(zr,k),7*19)==1)
            S=V.sigma(zr,k); assert Q>S
            costs=[]
            while zr**k<min(costs,default=V.B+1):
                S=V.sigma(zr,k)
                if gcd(S,7*19)==1:
                    assert Q>S
                    costs.append(zr**k*V.strip(S,X*D))
                k+=2
            assert costs and zr**k>=min(costs)
            prices.append(min(costs))
        M=X*(D//prod(rs))*prod(prices); assert M==L and Q*M>V.B,(i,V.floor10(M),V.floor10(L),V.floor10(Q*M))
        vals[i]=V.floor10(Q*M)
    # These distinct ordinary roots cannot contribute to t-supply: no
    # allowed odd order divides k+1, and residue 1 is excluded separately.
    # For k=4,2 the indicated child is forced; above those exponents use
    # power only. The Euler prime exceeds all four roots for i>=12.
    branches=((38903,4,2290569831247963921),(987391,2,324980658091))
    order_factors=(2,3,11,17,61,7321,6304673)
    assert t-1==2**5*prod(order_factors[1:]) and all(V.PrimeCheck.prime64(r) for r in order_factors)
    assert 3**5099>V.B
    ods={1}
    for d in order_factors[1:]:ods|={m*d for m in tuple(ods)}
    ods={o for o in ods if 1<o<=5100}
    roots={r for p,k,q in branches for r in (p,q)};assert len(roots)==4 and not roots & {11,t}
    assert all(V.PrimeCheck.prime64(r) and r%t!=1 and all(pow(r,o,t)!=1 for o in ods) for r in roots)
    mult=1
    for p,k,q in branches:
        assert D%p==0 and min(j for j in range(2,k+1,2) if gcd(V.sigma(p,j),7*19)==1)==k
        assert V.sigma(p,k)%q==0
        mult*=min(p**(k+2),p**k*q**2)
    fn,fd=map(int,z['F']);assert fn>0 and fd>0
    for i in range(12,15):
        Q=2*t**i-1; assert Q>max(roots)
        L=X*Q*t**(2*(51-i))*fd*mult; assert L>V.B*fn
        vals[i]=V.floor10(L//fn)
    out=dict(status='VERIFIED_CONDITIONAL_PARTIAL',key=[11,16],f=52,alpha=1,added=sorted(vals),old_i=list(range(12)),remaining=sorted(set(range(12,52))-set(vals)),new_complete_fibers=[],min_floor=min(vals.values()),low_floors={i:vals[i] for i in range(12,15)},frozen_v2_sha256=hashlib.sha256(raw.replace(bytes((13,10)),bytes((10,)))).hexdigest())
    print(out)
    if a.output:
        assert a.output.resolve().parent==H
        a.output.write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__': main()
