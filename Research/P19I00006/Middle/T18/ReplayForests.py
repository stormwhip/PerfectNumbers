"""Check the promoted exact-satellite forest leaves for (19,18), t=18."""
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import gzip
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
sys.path[:0] = [str(HERE), str(R/'Nov25/Compose'), str(R/'P7I00007/H2Next')]
from Replay import B, Q, P, S, base, axis, branch_cuts, internal_cut, sigma
import Compose
from BigPrime import certify_ecpp, prime64


def verify_join_base():
    assert __debug__
    A, C = base()
    fdata = axis(A,C)
    packet = (HERE/'SatelliteForests.json.gz').read_bytes()
    assert sha256(packet).hexdigest() == '25688890b0bd1346a9109c52415f1f2b83912a7ab5592872757a31fdf4495340'
    d = json.loads(gzip.decompress(packet))
    assert set(d) == {'ec', 'pock', 'leaves', 'bans'} and not d['ec'].keys() & d['pock'].keys()

    @cache
    def prime(z):
        if z < 2**64:
            return prime64(z)
        if str(z) in d['ec']:
            return certify_ecpp(z, d['ec'][str(z)])
        rows = d['pock'][str(z)]
        ps = set()
        k = 1
        for q,e,a in rows:
            assert q not in ps and 1<q<z and prime(q) and 1<=e<=z.bit_length() and 1<a<z
            assert pow(a,z-1,z)==1 and gcd(pow(a,(z-1)//q,z)-1,z)==1
            k *= q**e
            ps.add(q)
        assert (z-1)%k==0 and k*k>z
        return True

    from Exhaustive import replay as exhaustive
    fixed_euler_replay = runpy.run_path(str(HERE.parents[1]/'Small/Replay.py'))['independent_forest']
    expected = [5,6,8,9,12,13,14,16,17,18,20,21,25,26,28,32,33,34,36,37,38,40,41,44,45,46,48,49,50,52,53,54,56,57,60,61,62,64,65,68,69,70,72,73,74,76,77,78,80,81,82,84,85,86]
    assert sorted(map(int,d['leaves'])) == expected and d['bans'].keys()<=d['leaves'].keys()
    def abundance(z,e):return Fraction(sigma(z,e),z**e)
    def minexp(z,c,f):
        even = c+c%2
        return even if f%2 or z%4!=1 else min(even,c+(1-c)%4)
    for f in expected:
        x, D, raw_sigma = fdata[f]
        k,o = d['leaves'][str(f)]
        bad = d['bans'].get(str(f),[])
        assert len(bad)==len(set(bad)) and all(p not in {2,P,Q,S,*k} and prime(p) for p in bad)
        lower = Fraction(raw_sigma,x)
        for p in k:
            assert prime(p) and D%p==0
            lower *= abundance(p,minexp(p,Compose.valuation(D,p),f))
        assert lower<=2
        assert all(lower*abundance(p,minexp(p,1,f))>2 for p in bad)
        s = Compose.State([(P,18),(Q,18),(S,f)],absent=bad)
        assert not s.conflict and s.X==x and s.D==D and s.bad==tuple(sorted(bad))
        Compose.validate_forest(s,k,o,180,prime)
        v,_=Compose.Forest(s,k,o,180).lower()
        independent = fixed_euler_replay(s,k,o) if f%2 else exhaustive(s,k,o)
        assert v>B and independent>B, f
        print(json.dumps({'f':f,'roots':len(k),'edges':len(o),'compose_decimal_floor':len(str(v))-1}),flush=True)
    from TertiaryReplay import verify as verify_tertiary
    arithmetic = branch_cuts(fdata,C)
    deeper = []
    for f in (10,24,42,58):
        d = json.loads(gzip.decompress((HERE/f'Tertiary{f}.json.gz').read_bytes()))
        result = verify_tertiary(f,d,fdata[f])
        assert result['whole_satellite_fiber_closed']
        deeper.append(f)
    covered = sorted(set(expected) | set(arithmetic) | set(deeper))
    remaining = sorted(set(fdata)-set(covered))
    assert len(covered)==61 and remaining==[1,2,4,22,30]
    return {'key':[19,18], 't':18, 'status':'OPEN', 'satellite':S,
            'closed_exact_satellite_by_forest':expected,
            'closed_exact_satellite_by_arithmetic':arithmetic,
            'closed_exact_satellite_by_tertiary_union':deeper,
            'closed_exact_satellite_union':covered,
            'remaining_exact_satellite':remaining,
            'Q_internal_Euler_return_excluded_from':internal_cut(C)}


def main():
    print(json.dumps(verify_join_base()),flush=True)


if __name__=='__main__':
    main()
