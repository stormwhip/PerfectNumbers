"""Portable fast boundary and certificate-rejection controls."""
import gzip
import json
from math import gcd
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyBand import HERE,check,scope,n


class Bounds(unittest.TestCase):
    def sample(self):
        src=json.loads(gzip.decompress((HERE/'Band010000000.json.gz').read_bytes()))
        lo,hi = 10_000_000,10_001_000
        return {'lo':lo,'hi':hi,'witnesses':{k:v for k,v in src['witnesses'].items() if lo<int(k)<=hi}}

    def test_bruteforce_parity(self):
        for lo,hi in ((10_000_001,10_000_883),(15_000_123,15_009_999),(99_990_011,100_000_000)):
            ws=set()
            for q in range(lo+1,hi+1):
                if q%4==1 and gcd(q*(q+1),n.BANS*n.P*n.S)==1 and n.prime(q) and gcd(n.sig(q),n.BANS)==1:
                    ws.add(q)
            self.assertEqual(set(scope(lo,hi)),ws)

    def test_coverage_and_wrong_band(self):
        row=self.sample()
        self.assertTrue(row['witnesses'])
        self.assertEqual(check(row)['remaining'],0)
        key=next(iter(row['witnesses']))
        proof=row['witnesses'].pop(key)
        with self.assertRaisesRegex(ValueError,'incomplete'):
            check(row)
        row['witnesses']['0'+key]=proof
        with self.assertRaisesRegex(ValueError,'out-of-domain'):
            check(row)
        with self.assertRaisesRegex(ValueError,'bad band'):
            scope(9_999_999,10_000_002)


if __name__=='__main__':
    unittest.main()
