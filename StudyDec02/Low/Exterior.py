"""Last low cell: outside the ownership graph all active nodes are ordinary; inside, a linear Euler cannot supply Z. High Euler and ordinary certificates cover complementary alternatives."""
from pathlib import Path
import gzip,json,sys,hashlib,time
from math import prod
from functools import cache
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(H));import Price162 as P
sys.path.insert(0,str(R/'Research/GeminiMorning2400/Key11x6'));import Verify11x6 as I
V=P.V;T,Z=P.T,P.Z
if not __debug__:raise RuntimeError('assertions required')
def check(raw):
    d=json.loads(gzip.decompress(raw));rows=[(11,18),(T,30),(Z,22),(461,2)];z0=461;assert d['rows']==[list(r) for r in rows] and d['ordinary_only'] is True and not d['absent'];c=d['cert'];rs=c['roots'];es=c['owners'];h=c['head'];book=d['ecpp'];used=set();P.C.check();P.ordinary28()
    @cache
    def prime(z):
        assert type(z)==int and z>2;n=z
        if n>=2**64:
            used.add(str(z));chain=book[str(z)];assert chain
            for row in chain:
                assert row[0]==n;n=V.PrimeCheck.level(*row);assert n==V.C.pc.level(*row)
        assert V.PrimeCheck.prime64(n) and V.C.pc.prime64(n);return True
    assert all(prime(z) for z,k in rows) and V.sigma(Z,22)%461==0;S=prod(V.sigma(z,k) for z,k in rows);assert [e-V.value(S,z) for z,e in rows[1:3]]==[29,21]
    st=V.C.State(rows);u=I.State(rows);assert not st.conflict and not u.conflict and u.X==st.X and u.D==st.D
    V.C.validate_forest(st,rs,es,h,prime);assert I.validate_shape(u,rs,es,h);ff=V.C.Forest(st,rs,es,h);w=ff.base*prod(ff.node(z,b,0) for z,b in ff.c.items());u.fixed_euler=True  # all graph nodes are ordinary in the exterior case; exact prefix remains unchanged
    assert w==I.forest_lower_indep(u,rs,dict(es),h)>V.B and V.floor10(w)==c['floor'];assert used==set(book)
    eligible=[z for z in ff.V if z%4==1 and all((z+1)%p for p in st.bad)];assert all((z+1)%Z for z in eligible);inside=st.X*Z**(28*21);assert inside>V.B
    return dict(whole_cell=True,rows=rows,exterior_floor=V.floor10(w),interior_alpha1_floor=V.floor10(inside),interior_positions=len(eligible),high_euler_floor=P.C.check()['floor'],ecpp=len(used),sha256=hashlib.sha256(raw).hexdigest())
if __name__=='__main__':
    t=time.process_time();w=time.monotonic();ans=check((H/'Exterior.json.gz').read_bytes());print(json.dumps(dict(**ans,cpu=time.process_time()-t,wall=time.monotonic()-w),indent=2))
