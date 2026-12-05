"""Negative replay tests: omitted partition member and weakened forest."""
from pathlib import Path
import copy
import json
import runpy
import unittest

HERE=Path(__file__).resolve().parent
REPLAY=runpy.run_path(str(HERE/'Leverage7Replay.py'))['replay']


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((HERE/'Leverage7Certificate.json').read_bytes())

    def test_omitted_final_even_case(self):
        del self.data['final']['2']
        with self.assertRaisesRegex(ValueError,'overlap/omission'):
            REPLAY(self.data)

    def test_weakened_root_certificate(self):
        self.data['final']['1']['roots']=[]
        with self.assertRaisesRegex(ValueError,'not a verified strict contradiction'):
            REPLAY(self.data)

    def test_omitted_e2_case_in_full_certificate(self):
        full=json.loads((HERE/'Leverage7FullCertificate.json').read_bytes())
        del full['two']['2']
        with self.assertRaisesRegex(ValueError,'full certificate overlap/omission'):
            REPLAY(full)

    def test_injected_out_of_domain(self):
        self.data['direct']['18']=copy.deepcopy(self.data['direct']['2'])
        with self.assertRaisesRegex(ValueError,'overlap/omission'):
            REPLAY(self.data)


if __name__=='__main__':
    unittest.main()
