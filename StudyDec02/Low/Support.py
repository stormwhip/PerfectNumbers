"""Cold support-aware replay. Never promotes an unproved complementary branch."""
import argparse,gzip,hashlib,json,math,sys,time
from pathlib import Path
from fractions import Fraction
from functools import cache
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/CrossKeys2400'));import Verify as V
sys.path.insert(0,str(R/'Research/GeminiMorning2400/Key11x6'));import Verify11x6 as I
if not __debug__:raise RuntimeError('assertions required')
sys.set_int_max_str_digits(0);V.bind(R);Q=V.PIVOTS[11,18]
def check(raw):
    d=json.loads(gzip.decompress(raw));book=d['ecpp'];used=set();tab={}
    @cache
    def prime(q):
        assert type(q)==int and q>2;n=q
        if n>=2**64:
            used.add(str(n));chain=book[str(n)];assert chain
            for row in chain:
                assert row[0]==n;n=V.PrimeCheck.level(*row);assert n==V.C.pc.level(*row)
        assert V.PrimeCheck.prime64(n) and V.C.pc.prime64(n);return True
    def ratio(q,k):return Fraction(V.sigma(q,k),q**k)
    assert prime(Q) and prime(11) and V.sigma(11,18)==Q
    for f,ab,rows,c in d['branches']:
        assert rows[:2]==[[11,18],[Q,f]] and len(set(p for p,k in rows))==len(rows) and all(prime(p) for p,k in rows)
        if f==1:
            # Q^1 fixes the Euler slot, hence 5,31 (and 3 if present) are ordinary.
            assert rows[2:]==[] and ab==[3] and V.sigma(Q,1)%(2*5*31)==0 and all(prime(p) for p in (3,5,31));assert math.prod(ratio(z,2) for z in (11,3,5,31))>2;label='1/all'
        else:
            assert f==2 and all(prime(p) for p in (3,5,13,79)) and V.sigma(Q,2)%(3*79)==0 and V.sigma(3,2)==13
            # v3 even. For v3=2 count forced 13; for v3>=6 allow v5=1;
            # for v3=4, v5>=2 is impossible. 79 is ordinary (3 mod 4).
            for e,b,extra in [(2,1,ratio(13,1)),(6,1,1),(4,2,1)]:assert ratio(11,18)*ratio(79,2)*ratio(3,e)*ratio(5,b)*extra>2
            if ab==[5]:assert not rows[2:];label='2/no5'
            else:
                assert rows[2:]==[[3,4],[5,1]];sys.path.insert(0,str(H));from bans import abundance_bans
                permitted=set(abundance_bans(rows,[79,17881,353461951,24971188701246393499693],lambda z: prime(z) if z>=2**64 else V.C.pc.prime64(z)));assert set(ab)<=permitted and len(set(ab))==len(ab);label='2/has5'
        assert label not in tab and set(c)=={'method','roots','owners','head','floor'} and c['method']=='forest';rr=c['roots'];es=c['owners'];h=c['head'];s=V.C.State(rows,absent=ab);ss=I.State(rows,absent=ab);assert not s.conflict and not ss.conflict and s.D==ss.D and s.X==ss.X
        V.C.validate_forest(s,rr,es,h,prime);assert I.validate_shape(ss,rr,es,h);x=V.C.Forest(s,rr,es,h).lower()[0];assert x==I.forest_lower_indep(ss,rr,dict(es),h) and V.floor10(x)==c['floor'];tab[label]=dict(floor=c['floor'],strict=x>V.B,edges=len(es))
    assert used==set(book);whole=[]
    if tab.get('1/all',{}).get('strict'):whole.append(1)
    if all(tab.get(k,{}).get('strict') for k in ('2/no5','2/has5')):whole.append(2)
    return dict(results=tab,whole=whole,sha256=hashlib.sha256(raw).hexdigest(),ecpp=len(used))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file',type=Path);a=p.parse_args();t=time.process_time();w=time.monotonic();out=check(a.file.read_bytes());print(json.dumps(dict(**out,cpu=time.process_time()-t,wall=time.monotonic()-w),indent=2))
