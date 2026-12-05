"""Cold acceptance and in-memory mutation tests for the new first fibers."""
import json
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Batch7ScalingReplay import verify


class BytesPacket:
    def __init__(self, raw):
        self.raw=raw

    def read_bytes(self):
        return self.raw


class FirstFibers(unittest.TestCase):
    def load(self,f=34):
        return json.loads((HERE/f'Batch7ScalingF{f}.json').read_bytes())

    def reject(self,packet,reason):
        with self.assertRaisesRegex(ValueError,reason):
            verify(BytesPacket(json.dumps(packet).encode('ascii')))

    def test_independent_receipts(self):
        for f in (20,32,34):
            with self.subTest(first=f):
                got=verify(HERE/f'Batch7ScalingF{f}.json')
                self.assertEqual(got,json.loads((HERE/f'Batch7ScalingF{f}Receipt.json').read_bytes()))
                self.assertEqual(got['new_complete'],[f])
                self.assertFalse(got['key_closed'])
                self.assertEqual(got['shards_claimed'],0)

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError,'duplicate key first'):
            verify(BytesPacket(b'{"first":34,"first":32}'))

    def test_other_first(self):
        packet=self.load()
        packet['first']=66
        self.reject(packet,'not an open')

    def test_deleting_forest_destroys_strictness(self):
        packet=self.load()
        packet['proof']['roots']=[]
        packet['proof']['owners']=[]
        packet['ecpp']={}
        self.reject(packet,'strict integer bounds')

    def test_missing_prime_chain(self):
        packet=self.load()
        packet['ecpp'].pop(next(iter(packet['ecpp'])))
        self.reject(packet,'certificate|unproved|prime/scope')

    def test_missing_live_split(self):
        packet=self.load(); p=max(packet['proof']['roots'])
        keep={str(p):packet['ecpp'][str(p)]} if p>=2**64 else {}
        packet['proof']={'pivot':p,'cases':{}}
        packet['ecpp']=keep
        self.reject(packet,'complete compatible domain')


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
