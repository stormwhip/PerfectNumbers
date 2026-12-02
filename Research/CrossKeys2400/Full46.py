"""Strict offline acceptance of full (11,18) first fiber f46."""
import argparse,gzip,hashlib,json,sys,time
from functools import cache
from importlib.util import spec_from_file_location,module_from_spec
from math import gcd,prod
from pathlib import Path
H=Path(__file__).resolve().parent

def load(name,p):
    s=spec_from_file_location(name,p); m=module_from_spec(s);s.loader.exec_module(m);return m
V=load('V46',H/'Verify.py'); S=load('Supplier46',H/'Supplier46.py'); E=load('EulerTail',H/'EulerTail.py')

def main():
    if not __debug__:raise SystemExit('cannot use -O')
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--packet',required=True,type=Path);p.add_argument('--output',type=Path);a=p.parse_args();start=time.monotonic()
    repo=a.repo.resolve();V.bind(repo); C=V.C; T=S.T; R=[(11,18),(T,46)]
    X,D,h,ban,con=V.state(R);assert not h and not con and ban==(19,7) and D==V.sigma(T,46)
    assert V.sigma(11,18)==T and V.PrimeCheck.prime64(11) and V.PrimeCheck.prime64(T) and V.sigma(T,46)%T==1
    baseline=json.loads((repo/'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json').read_bytes())['11:18']; assert 46 in baseline['remaining'] and 46 not in baseline['accepted']
    fs,tail=V.children([(11,18)],T);assert (len(fs),tail)==(37,127) and set(fs)==set(baseline['remaining'])|set(baseline['accepted'])
    F,loss,checks,_=E.calc(T,S.FACTORS,45,V.PrimeCheck.prime64,False); orders=S.divisor_orders(V.PrimeCheck.prime64)
    SE,el,ec,eo=E.calc(T,S.FACTORS,45,V.PrimeCheck.prime64,True)
    F5=F*SE; L5=X*T**90*F5.denominator; assert L5>S.B*F5.numerator
    tail5=V.floor10(L5//F5.numerator)
    raw=a.packet.read_bytes(); d=json.loads(gzip.decompress(raw));assert set(d)=={'roots','edges','ecpp'}
    roots=d['roots']; edges={int(q):{int(k):rs for k,rs in v.items()} for q,v in d['edges'].items()}
    book=d['ecpp']; owner={}; allq=set(roots);used=set()
    assert len(roots)==len(allq) and all(D%q==0 for q in roots)
    for q,assign in edges.items():
        for k,zs in assign.items():
            s=V.sigma(q,k);assert k>=2 and not k%2 and gcd(s,7*19)==1 and len(zs)==len(set(zs)) and zs
            for z in zs:
                assert z not in roots and s%z==0 and owner.setdefault(z,q)==q
                allq.add(z)
    assert set(edges)<=allq and not allq & {11,T,7,19}
    todo=list(roots);seen=set()
    while todo:
        q=todo.pop();assert q not in seen;seen.add(q);todo.extend(z for z,r in owner.items() if r==q)
    assert seen==allq and len(allq)==len(roots)+len(owner)
    for q in sorted(allq):
        assert type(q)==int and q>2 and q%T not in (0,1) and all(pow(q,o,T)!=1 for o in orders)
        z=q
        if q>=2**64:
            ch=book[str(q)];assert ch
            for row in ch:
                assert row[0]==z
                z=V.PrimeCheck.level(*row);assert C.pc.level(*row)==z
            used.add(str(q))
        assert V.PrimeCheck.prime64(z) and C.pc.prime64(z)
    assert used==set(book)
    @cache
    def bound(q,net):
        best=S.B+1;c=V.value(D,q) if net else 0
        for k in range(2,5100,2):
            if k<c:continue
            w=q**(k-c)
            if w>=best:return best
            if gcd(V.sigma(q,k),7*19)==1:best=min(best,w*prod(bound(z,net) for z in edges.get(q,{}).get(k,())))
        raise AssertionError('unproved exponent tail')
    P,M=(prod(bound(q,net) for q in roots) for net in (True,False))
    floors={};low={};high={}
    for i in range(46):
        m=T**i;Q=max(5,2*m-1);k=45-i
        # Odd divisors sums of ordinary atoms: if r=1 mod T, no contribution
        # since a+1<T; otherwise LTE is exactly v_T(r^order-1).
        # Euler LTE gives contribution i; tests size bound and no v_T(alpha+1).
        for alpha in (1,):
            Q0=Q**alpha; forced= M if Q>max(allq) else 1
            l=X*Q0*T**(2*k)*F.denominator*forced
            b=l//F.numerator
            if l>S.B*F.numerator:low[i,alpha]=V.floor10(b)
            # Euler e not in known X or D under residue quotient contradiction.
            h=X*D*Q0*P if Q>max(allq) and Q*((-D)%m)>D else 0
            if h>S.B:high[i,alpha]=V.floor10(h)
            if max(b,h)>S.B or l>S.B*F.numerator:floors[i,alpha]=V.floor10(max(b,h))
    if set(floors)!={(i,1) for i in range(46)}:
        print('open alpha=1',sorted(set((i,1) for i in range(46))-floors.keys()),'alpha>=5 certified floor',tail5,flush=True)
        raise AssertionError('uncovered alpha=1 classes')
    out=dict(status='VERIFIED_CONDITIONAL_FULL_FIBER',key=[11,18],closed=[46],proof_sha256=hashlib.sha256(raw).hexdigest(),nonsupplier_primes=len(allq),chain_subjects=len(book),odd_order_count=len(orders),lifts_checked=checks,losses={r:str(x) for r,x in loss.items()},euler_loss={r:str(x) for r,x in el.items()},euler_lifts=ec,alpha_ge5_bound_floor=tail5,minimum_bound_floor=min(min(floors.values()),tail5),floors={str(i):fl for (i,j),fl in floors.items()},seconds=round(time.monotonic()-start,3))
    print(out)
    if a.output:
        assert a.output.resolve().parent==H
        a.output.write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
