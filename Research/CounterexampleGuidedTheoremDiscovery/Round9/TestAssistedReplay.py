import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import AssistedReplay as a


class AssistedReplayTests(unittest.TestCase):
    def test_checked_scope(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'Packet.json'
            for f in (4,30):
                with patch.object(a,'invoke',return_value={'key':[7,24],'first':f}):
                    with self.assertRaises(ValueError):
                        a.forest_packet(path)
            with patch.object(a,'invoke',return_value={'key':[7,4],'first':2}):
                with self.assertRaises(ValueError):
                    a.forest_packet(path)

    def test_strict_leaf_and_missing_sibling(self):
        historical={'domain':[2,18],'complete':[18],'remaining':[2]}
        r={'key':[7,24],'first':2,'sha256':'fake','proof':{
            'pivot':11,'domain':[2,4],'tail':6,'cases':{'2':{'floor':2400}}}}
        x=a.compose_assisted(historical,[r])
        self.assertFalse(x['canonical_key_proved'])
        self.assertFalse(x['autonomous'])
        self.assertEqual(x['fibres'][2]['open_paths'],[((11,4),)])
        r['proof']['cases']['4']={'strict_arithmetic':True}
        x=a.compose_assisted(historical,[r])
        self.assertTrue(x['canonical_key_proved'])
        self.assertFalse(x['autonomous'])
        self.assertEqual(x['shards_claimed'],0)


if __name__=='__main__':
    unittest.main()
