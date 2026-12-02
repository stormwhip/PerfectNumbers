"""Isolated exact all-order paired-price proof for selected even (11,16)/(11,18) fibers."""
import argparse,gzip,hashlib,json,sys,time
from functools import cache
from importlib.util import spec_from_file_location,module_from_spec
from math import gcd,prod
from pathlib import Path
H=Path(__file__).resolve().parent

def load(name,path):
    s=spec_from_file_location(name,path);m=module_from_spec(s);s.loader.exec_module(m);return m
V=load('CrossKeyArithmetic',H/'Verify.py');E=load('EulerTailKernel',H/'EulerTail.py')
PARAMS={
 (11,16): (50544702849929377,{2:5,3:1,11:1,17:1,61:1,7321:1,6304673:1},{10,13,25,26},(47,143)),
 (11,18): (6115909044841454629,{2:2,3:3,7:1,11:1,19:1,37:1,590077:1,1772893:1},{9},(37,127)),
}

def verify(repo,key,f,raw):
    V.bind(repo.resolve()); C=V.C; t,fac,nest,expected=PARAMS[key];d=f-1
    assert f%2==0 and f>=2 and V.PrimeCheck.prime64(key[0]) and V.PrimeCheck.prime64(t) and V.sigma(*key)==t
    X,A,h,ban,con=V.state([key,(t,f)]);assert not h and not con and ban==(19,7) and A==V.sigma(t,f) and A%t==1
    baseline=json.loads((repo/'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json').read_bytes())[':'.join(map(str,key))]; ks,tail=V.children([key],t)
    assert (len(ks),tail)==expected and set(ks)==set(baseline['remaining'])|set(baseline['accepted']) and f in set(baseline['remaining'])-nest
    rawdata=json.loads(gzip.decompress(raw));assert set(rawdata)=={'roots','edges','ecpp'}
    ordinary,ol,on,oo=E.calc(t,fac,d,V.PrimeCheck.prime64,False);euler,el,en,eo=E.calc(t,fac,d,V.PrimeCheck.prime64,True)
    tt,orders=E.all_orders(fac,False);assert tt==t
    roots=rawdata['roots'];edges={int(q):{int(k):zz for k,zz in v.items()} for q,v in rawdata['edges'].items()};book=rawdata['ecpp'];owner={}; labels=set(roots)
    assert roots and len(roots)==len(labels) and all(A%r==0 for r in roots)
    for q,assign in edges.items():
        assert assign
        for k,zz in assign.items():
            s=V.sigma(q,k);assert k>=2 and k%2==0 and gcd(s,133)==1 and zz and len(zz)==len(set(zz))
            for z in zz:
                assert z not in roots and z!=q and s%z==0 and owner.setdefault(z,q)==q
                labels.add(z)
    assert not labels & {2,7,11,19,t} and set(edges)<=labels and len(labels)==len(roots)+len(owner)
    queue=list(roots);seen=set()
    while queue:
        z=queue.pop();assert z not in seen;seen.add(z);queue.extend(r for r,q in owner.items() if q==z)
    assert seen==labels
    used=set()
    for q in labels:
        assert type(q)==int and q>2 and q%t not in (0,1) and all(pow(q,o,t)!=1 for o in orders)
        z=q
        if q>=2**64:
            chain=book[str(q)];assert chain
            for row in chain:
                assert row[0]==z
                z=V.PrimeCheck.level(*row);assert C.pc.level(*row)==z
            used.add(str(q))
        assert V.PrimeCheck.prime64(z) and C.pc.prime64(z)
    assert used==set(book)
    @cache
    def local(z,net):
        best=V.B+1;c=V.value(A,z) if net else 0
        for k in range(2,5100,2):
            if k<c:continue
            w=z**(k-c)
            if w>=best:return best
            if gcd(V.sigma(z,k),133)==1:best=min(best,w*prod(local(q,net) for q in edges.get(z,{}).get(k,())))
        raise ValueError('unpriced ordinary exponent tail')
    M,P=[prod(local(r,net) for r in roots) for net in (False,True)];hi=max(labels)
    @cache
    def clipped(z,threshold,net,excluded=0):
        # Retain primes guaranteed not to be Euler, either by parity or by
        # lying below Q. Cut subtrees at every possible Euler node.
        if z==excluded:return 1
        if not excluded and z%4==1 and z>=threshold and gcd(z+1,133)==1:return 1
        c=V.value(A,z) if net else 0
        best=V.B+1
        for k in range(2,5100,2):
            if k<c:continue
            w=z**(k-c)
            if w>=best:return best
            if gcd(V.sigma(z,k),133)==1:
                best=min(best,w*prod(clipped(q,threshold,net,excluded) for q in edges.get(z,{}).get(k,())))
        raise ValueError('unpriced ordinary exponent tail')
    MO=prod(clipped(r,1,False) for r in roots)
    O=ordinary*euler
    euler_nodes=sorted(z for z in labels if z%4==1 and gcd(z+1,133)==1)
    # If a compulsory root itself is Euler at alpha=1, test the exact
    # odd divisor-sum part against fixed component valuations and abundance.
    # Inconsistent positions can be eliminated from this finite case split.
    legal_euler_one={z for z in euler_nodes if not (A%z==0 and (lambda s:s[4] or s[0]*s[1]>V.B)(V.state([key,(t,f),(z,1)])))}
    @cache
    def price_except(net,z):
        # With a unique owner, only one path to the cut node changes;
        # unrelated subtrees retain their already-computed ordinary price.
        path={z}; q=z
        while q in owner:q=owner[q];path.add(q)
        @cache
        def compute(q):
            if q not in path:return local(q,net)
            if q==z:return 1
            best=V.B+1;c=V.value(A,q) if net else 0
            for k in range(2,5100,2):
                if k<c:continue
                w=q**(k-c)
                if w>=best:return best
                if gcd(V.sigma(q,k),133)==1:best=min(best,w*prod(compute(r) for r in edges.get(q,{}).get(k,())))
            raise ValueError('unpriced ordinary exponent tail')
        return prod(compute(r) for r in roots)
    # The Euler prime is either outside the entire forest, or equals exactly
    # one of its finitely many eligible nodes. Excluding that node alone is
    # tighter than simultaneously cutting all potential Euler positions.
    # If the exact Euler base is in the tree, distinguish whether it
    # can possibly supply t at any Euler exponent. If not, charge its
    # entire e^alpha outside the supplier product; else charge only other atoms.
    te,eorders=E.all_orders(fac,True);assert te==t
    worst=M
    for z in euler_nodes:
        no_sup=all(pow(z,o,t)!=1 for o in eorders)
        worst=min(worst,price_except(False,z)*(z**5 if no_sup else 1))
    qbig=X*t**(2*d)*O.denominator*max(MO,worst)//O.numerator
    bounds={};a1=[];a2=[]; improved=[]; failures={}
    # At alpha=1, i=min(v_t(e+1),d); the last class includes all higher valuations.
    for i in range(d+1):
        m=t**i;Q=max(5,2*m-1)
        safe_full=M if Q>hi else prod(clipped(z,Q,False) for z in roots)
        safe_net=P if Q>hi else prod(clipped(z,Q,True) for z in roots)
        l=X*Q*t**(2*(d-i))*ordinary.denominator*safe_full//ordinary.numerator
        r=X*A*Q*safe_net if Q*((-A)%m)>A else 0
        # Finite Euler location: use exact Euler base when it is one of our
        # nodes, even when it is in A. The anonymous complement keeps Q.
        out_l=X*Q*t**(2*(d-i))*ordinary.denominator*M//ordinary.numerator
        out_r=X*A*Q*P if Q*((-A)%m)>A else 0
        case_bound=max(out_l,out_r)
        for z in euler_nodes:
            if z not in legal_euler_one or min(V.value(z+1,t),d)!=i:continue
            exact_l=X*z*t**(2*(d-i))*ordinary.denominator*price_except(False,z)//ordinary.numerator
            exact_r=X*A*(z if A%z else 1)*price_except(True,z)
            case_bound=min(case_bound,max(exact_l,exact_r))
        if case_bound>max(l,r) and case_bound>V.B:improved.append(i)
        best=max(l,r,case_bound)
        if best>V.B:bounds[i]=V.floor10(best)
        else:failures[i]=V.floor10(best)
        if l>V.B:a1.append(i)
        if r>V.B:a2.append(i)
    uncovered=sorted(set(range(d+1))-bounds.keys());closed=not uncovered and qbig>V.B
    out=dict(status='VERIFIED_CONDITIONAL_FULL_FIBER' if closed else 'VERIFIED_CONDITIONAL_PARTIAL',key=key,f=f,capped_depth=d,last_i_includes_tail=True,closed=[f] if closed else [],alpha_ge5_excluded=qbig>V.B,alpha_ge5_floor=V.floor10(qbig),alpha1_lower_i=a1,alpha1_higher_i=a2,alpha1_open_i=uncovered,alpha1_open_floor=failures,alpha1_floors=bounds,alpha1_improved_by_euler_location=improved,eligible_euler_nodes=len(euler_nodes),minimum_floor=min([V.floor10(qbig),*bounds.values()]),roots=roots,ordinary_only_floor=V.floor10(MO),prime_labels=len(labels),chains=len(book),ordinary_lifts=on,euler_lifts=en,ordinary_loss=str(ordinary),euler_loss=str(euler),packet_sha256=hashlib.sha256(raw).hexdigest())
    return out

if __name__=='__main__':
    if not __debug__:raise SystemExit('cannot use -O')
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--packet',required=True,type=Path);p.add_argument('--key',required=True,choices=('11:16','11:18'));p.add_argument('--fiber',required=True,type=int);p.add_argument('--partial',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args();t0=time.monotonic()
    result=verify(a.repo,tuple(map(int,a.key.split(':'))),a.fiber,a.packet.read_bytes());assert result['closed'] or a.partial,result
    result['seconds']=round(time.monotonic()-t0,3);print(result,flush=True)
    if a.output:
        assert a.output.resolve().parent==H
        a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
