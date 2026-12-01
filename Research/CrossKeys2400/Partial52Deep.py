"""Offline disjoint-supplier forest extension of the partial (11,16) f52 price."""
import argparse,gzip,hashlib,json,sys
from functools import cache
from math import gcd,prod
from pathlib import Path
from subprocess import run,PIPE,STDOUT
from importlib.util import spec_from_file_location,module_from_spec
H=Path(__file__).resolve().parent
spec=spec_from_file_location('CrossKeysVerify',H/'Verify.py'); V=module_from_spec(spec);spec.loader.exec_module(V)

def main():
    if not __debug__: raise SystemExit('cannot use -O')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--packet',type=Path,default=H/'Price52Nonsuppliers.json.gz');p.add_argument('--output',type=Path);a=p.parse_args()
    V.bind(a.repo.resolve()); C=V.C
    folder=a.repo/'Research/AstraFinalAfternoon2400/Overnight1116'; raw=(folder/'Certificate11X16.json').read_bytes()
    r=run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(folder/'Verify11X16.py'),'--quiet'],stdout=PIPE,stderr=STDOUT,text=True,encoding='utf8',timeout=300)
    assert r.returncode==0,r.stdout[-3000:]
    prior=json.loads(raw)['price_ibranch']['52']; assert prior['d']==51 and prior['alpha1_closed_i']==list(range(12)) and prior['alpha1_open_i']==list(range(12,52)) and prior['alpha_ge5_closed_i']==list(range(52))
    t=V.PIVOTS[11,16]; rows=[(11,16),(t,52)]; assert V.PrimeCheck.prime64(t) and V.sigma(11,16)==t
    X,D,h,_,bad=V.state(rows); assert D==V.sigma(t,52) and not h and not bad
    packed=a.packet.read_bytes(); doc=json.loads(gzip.decompress(packed));assert set(doc)=={'roots','edges','ecpp'}
    roots=doc['roots']; edges={int(q):{int(k):xs for k,xs in d.items()} for q,d in doc['edges'].items()}; primes=doc['ecpp'];used=set()
    order_factors=(3,11,17,61,7321,6304673)
    assert t-1==2**5*prod(order_factors) and all(V.PrimeCheck.prime64(r) for r in order_factors)
    assert 3**5099>V.B
    orders={1}
    for d in order_factors:orders|={o*d for o in tuple(orders)}
    orders={o for o in orders if 1<o<=5100}
    parents={}; allq=set(roots)
    assert len(roots)==len(allq) and all(D%q==0 for q in roots)
    for q,assign in edges.items():
        for k,zs in assign.items():
            S=V.sigma(q,k); assert k>=2 and not k%2 and gcd(S,7*19)==1 and len(zs)==len(set(zs))
            for z in zs:
                assert z not in roots and S%z==0 and parents.setdefault(z,q)==q
                allq.add(z)
    assert set(edges)<=allq and not allq & {11,t} and len(allq)==len(roots)+len(parents)
    todo=list(roots);seen=set()
    while todo:
        q=todo.pop(); assert q not in seen;seen.add(q)
        todo.extend(z for z,p in parents.items() if p==q)
    assert seen==allq
    for q in sorted(allq):
        assert q>2 and q%t!=1 and q%t!=0 and all(pow(q,o,t)!=1 for o in orders)
        z=q
        if q>=2**64:
            chain=primes[str(q)]; assert chain
            for row in chain:
                assert row[0]==z; z=V.PrimeCheck.level(*row); assert C.pc.level(*row)==z
            used.add(str(q))
        assert V.PrimeCheck.prime64(z) and C.pc.prime64(z)
    assert used==set(primes)
    @cache
    def price(q,strip_known):
        # Only actual prime powers charged; anonymous outgoing cofactors are
        # never charged, so nothing can overlap the t-supplier product.
        best=V.B+1
        for k in range(2,5100,2):
            powq=q**k
            c=V.value(D,q) if strip_known else 0
            w=powq//q**c if k>=c else 0
            if w>=best:return best
            if k>=c and gcd(V.sigma(q,k),7*19)==1:
                v=w*prod(price(z,strip_known) for z in edges.get(q,{}).get(k,()))
                best=min(best,v)
        raise AssertionError('ordinary exponent tail was not bounded')
    M=prod(price(q,False) for q in roots); P=prod(price(q,True) for q in roots)
    fn,fd=map(int,prior['F']);assert fn>0 and fd>0
    low={}; high={}
    for i in prior['alpha1_open_i']:
        m=t**i; Q=2*m-1; assert Q>max(allq)
        L=X*Q*t**(2*(51-i))*fd*M
        if L>V.B*fn: low[i]=V.floor10(L//fn)
        # For e|D the quotient D/e is >= (-D) mod t^i, impossible under
        # this exact comparison; Euler e is outside XD and all tree nodes.
        # The tree charges only prime powers beyond their occurrence in D.
        if Q*((-D)%m)>D and X*D*Q*P>V.B: high[i]=V.floor10(X*D*Q*P)
    assert low and high
    out=dict(status='VERIFIED_CONDITIONAL_PARTIAL',key=[11,16],f=52,alpha=1,added=sorted(set(low)|set(high)),new_complete_fibers=[],nonsupplier_primes=len(allq),multiplier=M,net_multiplier=P,low_floors=low,high_floors=high,frozen_v2_sha256=hashlib.sha256(raw.replace(bytes((13,10)),bytes((10,)))).hexdigest(),price_packet_sha256=hashlib.sha256(packed).hexdigest())
    print(out)
    if a.output:
        assert a.output.resolve().parent==H
        a.output.write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__': main()
