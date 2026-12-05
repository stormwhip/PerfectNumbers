"""Unit and end-to-end controls for local absence proof authentication."""
import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from AutoAbsence import HERE, Q, derive_absences, positive_witness, verify_packet


def translate_fixture():
    packet=json.loads((HERE.parent/'Round6/LowFourPacket.json').read_bytes())
    return {'key':packet['key'],'first':packet['first'],'ecpp':packet['ecpp'],
            'proof':{'pivot':packet['pivot'],'absent':[3],
                     'cases':{g:{'absent':[3],'forest':forest} for g,forest in packet['cases'].items()}}}


class Tests(unittest.TestCase):
    def test_derivation(self):
        base=[(7,24)]
        self.assertEqual(derive_absences(base),{})
        self.assertEqual(derive_absences(base+[(3,2)])[5],{'positive':3,'kind':'input','row':[3,2]})
        self.assertEqual(derive_absences(base+[(5,2)])[3],{'positive':5,'kind':'input','row':[5,2]})
        self.assertEqual(derive_absences(base+[(31,2)])[5],{'positive':3,'kind':'sigma','row':[31,2]})
        self.assertEqual(derive_absences(base+[(31,4)])[3],{'positive':5,'kind':'sigma','row':[31,4]})
        self.assertEqual(positive_witness(base+[(13,1)],7),{'kind':'input','row':[7,24]})
        self.assertEqual(positive_witness(base+[(11,1)],3),{'kind':'sigma','row':[11,1]})
        self.assertIsNone(positive_witness(base+[(5,2)],3))
        self.assertEqual(set(derive_absences(base+[(31,14)])),{3,5})

    def test_forged_masks_and_shape(self):
        forest={'roots':[],'owners':[],'head':64}
        p={'key':[7,24],'first':2,'proof':{'absent':[3],'forest':forest},'ecpp':{}}
        with self.assertRaisesRegex(ValueError,'unsupported absence'):
            verify_packet(p)
        p['first']=4
        for absence in ([5],[3,5],[7],[19],[3,3],[False]):
            p['proof']['absent']=absence
            with self.subTest(absence=absence), self.assertRaises(ValueError):
                verify_packet(p)
        p['proof']={'strict_arithmetic':True}
        with self.assertRaisesRegex(ValueError,'bad node schema'):
            verify_packet(p)
        q=translate_fixture()
        q['proof']['cases']={'1':next(iter(q['proof']['cases'].values()))}
        with self.assertRaisesRegex(ValueError,'case outside live exact domain'):
            verify_packet(q)

    def test_partial_masked_and_unmasked(self):
        p=translate_fixture(); q=p['proof']['pivot']
        p['ecpp']={str(q):p['ecpp'][str(q)]}
        p['proof']['cases']={}
        a=verify_packet(p); self.assertEqual(a['new_complete'],[])
        self.assertEqual(len(a['open_paths']),10)
        self.assertEqual(len(a['absence_paths']),5)
        self.assertEqual(a['proof']['cases']['1'],{'strict_arithmetic':True})
        del p['proof']['absent']; b=verify_packet(p)
        self.assertEqual(len(b['open_paths']),15)
        self.assertEqual(b['proof']['domain'],a['proof']['domain'])

    def test_nested_mask_not_a_claim(self):
        p=translate_fixture(); q=p['proof']['pivot']
        p['ecpp']={str(q):p['ecpp'][str(q)]}
        p['proof']['cases']={'2':{'pivot':5,'cases':{}}}
        out=verify_packet(p)
        a=out['proof']['cases']['2']
        self.assertEqual(a['active_absent'],[19,3]); self.assertEqual(a['evidence']['3']['row'],[Q,4])
        self.assertLess(len(a['live_domain']),len(a['domain']))
        for g in a['absence_closed']:
            self.assertEqual(a['cases'][str(g)],{'strict_arithmetic':True})

    def test_full_translated_packet(self):
        p=translate_fixture(); a=verify_packet(p)
        self.assertEqual(a['new_complete'],[p['first']]); self.assertFalse(a['open_paths'])
        self.assertEqual(a['proof']['tail'],44); self.assertEqual(len(a['proof']['domain']),15)
        self.assertEqual(len(a['strict_leaf_paths']),10); self.assertEqual(len(a['absence_paths']),5)
        self.assertEqual(a['proof']['cases']['2']['floor'],2435)


if __name__=='__main__': unittest.main()
