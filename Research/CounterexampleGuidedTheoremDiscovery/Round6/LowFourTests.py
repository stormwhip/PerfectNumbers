"""Mutation controls for the f=4 complete packet; no discovery dependencies."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from LowFourReplay import HERE, verify


class PacketTests(unittest.TestCase):
    def test_invalid_scope_coverage_and_prime(self):
        packet=json.loads((HERE/'LowFourPacket.json').read_bytes())
        variants = (
            lambda p:p.update(first=2),
            lambda p:p.update(pivot=p['pivot']+2),
            lambda p:p['cases'].pop('2'),
            lambda p:p['cases'].update({'1':p['cases']['2']}),
            lambda p:p['ecpp'].pop(str(p['pivot'])),
            lambda p:p['cases']['2']['roots'].append(3),
        )
        with TemporaryDirectory() as directory:
            path=Path(directory)/'packet.json'
            for i,mutate in enumerate(variants):
                with self.subTest(i=i):
                    obj=copy.deepcopy(packet); mutate(obj); path.write_text(json.dumps(obj),encoding='ascii')
                    with self.assertRaises((ValueError,AssertionError)):
                        verify(path)


if __name__=='__main__': unittest.main()
