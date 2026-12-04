"""Check the promoted exact-satellite forest leaves for (19,18), t=18."""
from functools import cache
from hashlib import sha256
from math import gcd
from pathlib import Path
import gzip
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
sys.path[:0] = [str(HERE), str(R/'Nov25/Compose'), str(R/'P7I00007/H2Next')]
from Replay import B, Q, P, S, sigma, base, axis
import Compose
from BigPrime import certify_ecpp, prime64


def main():
    assert __debug__
    A, C = base()
    fdata = axis(A,C)
    packet = (HERE/'SatelliteForests.json.gz').read_bytes()
    assert sha256(packet).hexdigest() == '820e6bcb2604093f8876fab9ceff34b20e89ba18e0b506a0b6cf288f45fce8da'
    d = json.loads(gzip.decompress(packet))
    assert set(d) == {'ec', 'pock', 'leaves'} and not d['ec'].keys() & d['pock'].keys()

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
    expected = [41,49,50,53,54,62,64,65,68,69,70,73,74,76,77,80,81,82,84,85,86]
    assert sorted(map(int,d['leaves'])) == expected
    for f in expected:
        x, D, _ = fdata[f]
        k,o = d['leaves'][str(f)]
        s = Compose.State([(P,18),(Q,18),(S,f)])
        assert not s.conflict and s.X==x and s.D==D and not s.bad
        Compose.validate_forest(s,k,o,180,prime)
        v,_=Compose.Forest(s,k,o,180).lower()
        independent = fixed_euler_replay(s,k,o) if f%2 else exhaustive(s,k,o)
        assert v>B and independent>B, f
        print(json.dumps({'f':f,'roots':len(k),'edges':len(o),'compose_decimal_floor':len(str(v))-1}),flush=True)
    print(json.dumps({'closed_exact_satellite':expected,'not_whole_t18':True}))


if __name__=='__main__':
    main()
