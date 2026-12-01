"""Close alpha>=5 at (11,16) f52/f60 with all admissible Euler orders."""
import argparse,hashlib,json,sys,time
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
H=Path(__file__).resolve().parent

def load(name,p):
    s=spec_from_file_location(name,p);m=module_from_spec(s);s.loader.exec_module(m);return m
E=load('EulerTail',H/'EulerTail.py');V=load('CrossKeyArithmetic',H/'Verify.py')
T=50544702849929377
FACTORS={2:5,3:1,11:1,17:1,61:1,7321:1,6304673:1}

def compute(repo,fs=(52,60)):
    V.bind(repo.resolve()); qprime=V.PrimeCheck.prime64
    assert qprime(11) and qprime(T) and V.sigma(11,16)==T
    domains,tail=V.children([(11,16)],T);assert (len(domains),tail)==(47,143) and all(f in domains for f in fs)
    d=max(fs)-1; OA,ol,ot,oo=E.calc(T,FACTORS,d,qprime,False); EA,el,et,eo=E.calc(T,FACTORS,d,qprime,True)
    F=OA*EA; result={}
    for f in fs:
        assert V.sigma(T,f)%T==1 and f%2==0
        X=11**16*T**f; L=X*T**(2*(f-1))*F.denominator
        # Separate only the total mass of positive-supply atoms. Each ordinary
        # prime can incur its single worst correction; the Euler correction is
        # conservatively a product over all possible deficient subjects.
        assert L>V.B*F.numerator
        lows=[]
        for i in range(12 if f==52 else 36):
            Q=max(5,2*T**i-1); W=X*Q*T**(2*(f-1-i))*OA.denominator
            assert W>V.B*OA.numerator
            lows.append(V.floor10(W//OA.numerator))
        result[f]=dict(alpha_ge5_floor=V.floor10(L//F.numerator),depth=f-1,alpha1_low_min_floor=min(lows),alpha1_low_i=list(range(len(lows))))
    return dict(key=[11,16],alpha='>=5',records=result,ordinary_losses={z:str(x) for z,x in ol.items()},euler_losses={z:str(x) for z,x in el.items()},ordinary_lifts=ot,euler_lifts=et,ordinary_orders=oo,euler_orders=eo,ordinary_factor=str(OA),euler_factor=str(EA))

if __name__=='__main__':
    if not __debug__:raise SystemExit('cannot use -O')
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--output',type=Path);a=p.parse_args(); t=time.monotonic()
    out=compute(a.repo);out.update(seconds=round(time.monotonic()-t,3),verifier_sha256=hashlib.sha256((H/'EulerTail.py').read_bytes()).hexdigest());print(out,flush=True)
    if a.output:
        assert a.output.resolve().parent==H
        a.output.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
