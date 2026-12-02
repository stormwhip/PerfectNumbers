"""Parity controls; run with python -I -S -B."""
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ExactDag import Index, Key, State, V22


def seed(bound=3, rows=''):
    return f'V22SEED1\nbound {bound}\n{rows}'


def tree(rows):
    return 'V22CERT1\n' + rows


class Controls(unittest.TestCase):
    def test_distinct_state_fields_and_normalization(self):
        idx = Index()
        for s in [seed(rows='exact 3 2\nban 19\npresent 13\n'),
                  seed(rows='present 13\nban 19\nexact 3 2\n'),
                  seed(4, 'exact 3 2\nban 19\npresent 13\n'),
                  seed(rows='exact 3 4\nban 19\npresent 13\n'),
                  seed(rows='exact 3 2\nban 19\n'),
                  seed(rows='exact 3 2\nban 11\npresent 13\n')]:
            self.assertFalse(idx.ingest(s, tree('open\n')).proved)
        self.assertEqual(idx.counts()['uniqueExactStates'], 5)
        self.assertEqual(idx.counts()['duplicateStateOccurrences'], 1)

    def test_all_children_required_and_transactional_invalid_import(self):
        idx = Index()
        root = seed(5, 'exact 3 2\n')
        self.assertFalse(idx.ingest(root, tree('split 13\nopen\nopen\n')).proved)
        count = idx.counts()
        self.assertNotIn(Key(100000, State(((3, 2),))), idx.graph_proved())
        for bad in ('split 13\nopen\n', 'open\nopen\n', 'split 13\nsize\nopen\n'):
            with self.assertRaises(ValueError):
                idx.ingest(root, tree(bad))
            self.assertEqual(idx.counts(), count)

    def test_exact_open_proved_overlap_not_claimed(self):
        idx = Index()
        s = seed(rows='exact 3 10\n')
        self.assertFalse(idx.ingest(s, tree('open\n')).proved)
        self.assertTrue(idx.ingest(s, tree('size\n')).proved)
        self.assertTrue(idx.ingest(s, tree('size\n')).proved)
        stats = idx.counts()
        self.assertEqual(stats['importedDistinctProvedRoots'], 1)
        self.assertEqual(stats['graphSupportedInputRoots'], 1)
        self.assertEqual(stats['graphSupportedOpenKeys'], 1)
        self.assertEqual(stats['duplicateAlternativeOccurrences'], 1)
        self.assertEqual(stats['newClosuresClaimed'], 0)

    def test_nontrivial_archived_tree(self):
        idx = Index()
        c = V22 / 'Certificates'
        s = (c/'Seven4222H166Seed.txt').read_text(encoding='ascii')
        t = (c/'Seven4222H166.txt').read_text(encoding='ascii')
        self.assertTrue(idx.ingest(s,t).proved)
        self.assertTrue(idx.ingest(s,t).proved)
        stats = idx.counts()
        self.assertEqual(stats['nodeOccurrences'], 4176)
        self.assertEqual(stats['duplicateStateOccurrences'], 2088)
        self.assertEqual(stats['importedDistinctProvedRoots'], 1)
        self.assertEqual(stats['graphSupportedInputRoots'], 1)


if __name__ == '__main__':
    unittest.main()
