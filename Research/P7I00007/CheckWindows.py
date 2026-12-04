"""Cold cross-check: separate reviewed pricing code and sigma-product enumeration."""
import json
import runpy
from fractions import Fraction
from math import gcd, prod
from pathlib import Path


def main():
    assert __debug__
    here = Path(__file__).resolve().parent
    repo = here.parents[1]
    archive = here.parent/'GeminiFrontier/November28'
    calc = runpy.run_path(str(archive/'Submitted.py'))
    cert = json.loads((archive/'Certificates.json').read_bytes())
    certs = calc['verify_pratt_certificates'](cert['CertifiedPrimes'])
    s = calc['G'](7,18)
    P = s//419
    bound = 10**2400
    assert s == 419*P and calc['canonical_bans'](7)==[19] and P % 4 == 3
    assert Fraction(s,7**18)*Fraction(13,9)*Fraction(6,5) > 2
    ledger = json.loads((repo/'StudyDec02/Key11x6/OpenFrontier.json').read_bytes())
    assert any(isinstance(v,dict) and v.get('P7_I00007')==[[7,18]] for v in ledger.values())
    data = json.loads((here/'Windows.json').read_bytes())
    assert sorted(map(int,data)) == [22,28,30,36,40,42,46,58]
    for key,record in data.items():
        h=int(key)
        U,exc = calc['compute_single_target_deficit_exact'](P, certs[P]['g'], 12,h-1,certs[P]['factors'],{7,P},{19},False)
        assert record['exception_bases']==sorted(exc) and U == Fraction(record['U_numerator'],record['U_denominator'])
        rows = [(7,18),(P,h)]
        X,T,S,D=calc['exact_state'](rows,[19],certs)
        assert D == 419*calc['G'](P,h) and T==S and T % P**2 and gcd(X,D)==1
        got={}
        for i in range(0,h):
            q=max(5,2*P**i-1)
            supply=P**(h-1-i)
            if Fraction(X*q*supply**12,U) > bound:continue
            assert i>=1 and q>419
            # All Euler exponents, stopping only at a raw size tail.
            for e in range(1,5032,4):
                A=q**e
                if X*A>bound:break
                if D*X*A>bound:continue
                if X*A*supply**12 > bound*U:continue
                if A*A*supply*T>2*bound:continue
                got.setdefault(str(i),[]).append(e)
            else:raise AssertionError('missing exponent tail')
        assert got==record['windows'],key
        print(f'h={h}: {len(got)} windows, {sum(map(len,got.values()))} (i,alpha) pairs')

if __name__=='__main__':main()
