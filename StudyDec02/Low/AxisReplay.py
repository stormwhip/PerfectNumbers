"""Check the entire f=1 axis, including absent-three conflicts and the monotone tail."""
import sys,json,gzip,hashlib,time
from pathlib import Path
from functools import cache
from math import prod
from fractions import Fraction
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/CrossKeys2400'));import Verify as V
sys.path.insert(0,str(R/'Research/GeminiMorning2400/Key11x6'));import Verify11x6 as I
if not __debug__:raise RuntimeError('requires assertions')
sys.set_int_max_str_digits(0);V.bind(R)
def check(raw):
    d=json.loads(gzip.decompress(raw));assert set(d)=={'edges','cases','ecpp'};book=d['ecpp'];used=set();Q=V.PIVOTS[11,18];p=278218153;rows=[(11,18),(Q,1)];edges=d['edges'];assert len(set(map(tuple,edges)))==len(edges)
    @cache
    def prime(z):
        assert type(z)==int and z>2;n=z
        if n>=2**64:
            used.add(str(n));chain=book[str(n)];assert chain
            for row in chain:
                assert row[0]==n;n=V.PrimeCheck.level(*row);assert n==V.C.pc.level(*row)
        assert V.PrimeCheck.prime64(n) and V.C.pc.prime64(n);return True
    assert V.sigma(11,18)==Q and (Q+1)%(2*5*31*p)==0 and all(prime(z) for z in (3,5,11,31,p,Q));assert prod(Fraction(V.sigma(z,2),z*z) for z in (3,5,11,31))>2
    ks,tail=V.children(rows,p);assert ks==list(range(2,140,2)) and tail==279;conflict=[];floors={};live=set();counted=set();cs=d['cases'];assert set(cs)<={str(k) for k in ks}
    for k in ks:
        rr=rows+[(p,k)];s=V.C.State(rr,absent=(3,));ss=I.State(rr,absent=(3,));assert s.conflict==ss.conflict and s.D==ss.D and s.X==ss.X
        if s.conflict:
            assert str(k) not in cs;conflict.append(k);continue
        if str(k) not in cs:continue
        h,fl,r,ix=cs[str(k)];assert all(type(i)==int and 0<=i<len(edges) for i in ix);es=[edges[i] for i in ix];live.update(ix);V.C.validate_forest(s,r,es,h,prime);assert I.validate_shape(ss,r,es,h);v=V.C.Forest(s,r,es,h).lower()[0];assert v==I.forest_lower_indep(ss,r,dict(es),h)>V.B and V.floor10(v)==fl;floors[k]=fl
    assert live==set(range(len(edges))) and used==set(book);op=sorted(set(ks)-set(conflict)-floors.keys());return dict(key=[11,18],first=1,pivot=p,tail=tail,admissible=len(ks),no3_conflicts=conflict,forest_floors=floors,open=op,complete=not op,sha256=hashlib.sha256(raw).hexdigest(),ecpp=len(used))
if __name__=='__main__':
    t=time.process_time();w=time.monotonic();out=check((H/'Axis1.json.gz').read_bytes());print(json.dumps(dict(**out,cpu=time.process_time()-t,wall=time.monotonic()-w),indent=2))
