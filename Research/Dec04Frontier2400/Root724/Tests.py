"""Scope and mutation controls for the exact (7,24) verifier."""
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
R = runpy.run_path(str(HERE / 'Replay.py'))


class ReplayTests(unittest.TestCase):
    def test_full_direct_domain_not_truncated_at_bare_tail(self):
        live, tail = R['domain']()
        self.assertEqual(live, list(range(2, 87, 2)))
        self.assertEqual(tail, 176)

    def test_zero_edge_positive(self):
        rec = R['new_forest'](R['domain']()[0], HERE / 'Forest80.json')
        self.assertEqual((rec['f'], rec['floor'], rec['owner_edges']), (80, 2446, 0))

    def test_exact_scope_and_lost_outgoing_mass(self):
        d = json.loads((HERE / 'Forest80.json').read_bytes())
        live = R['domain']()[0]
        with tempfile.TemporaryDirectory() as w:
            path = Path(w) / 'mutated.json'
            def replay(**change):
                path.write_text(json.dumps(d | change), encoding='ascii')
                return R['new_forest'](live, path)
            with self.assertRaisesRegex(ValueError, 'new directly compatible'):
                replay(f=84)
            with self.assertRaisesRegex(ValueError, 'new directly compatible'):
                replay(key=[7, 16])
            with self.assertRaisesRegex(ValueError, 'missing ECPP'):
                replay(ecpp={})
            with self.assertRaisesRegex(ValueError, 'root not compelled'):
                replay(roots=sorted(d['roots'] + [3]))
            with self.assertRaisesRegex(ValueError, 'strict bound'):
                replay(roots=[2551, 2801], ecpp={})

    def test_cycle_or_collision_fails(self):
        d = json.loads((HERE / 'Forest64.json').read_bytes())
        d['owners'].append([d['roots'][0], d['roots'][1]])
        with tempfile.TemporaryDirectory() as w:
            path = Path(w) / 'mutated.json'
            path.write_text(json.dumps(d), encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                R['new_forest'](R['domain']()[0], path)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    unittest.main()
