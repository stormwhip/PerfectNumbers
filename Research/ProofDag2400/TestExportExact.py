"""DAG export controls, including a proof assembled from two open origins."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ExactDag import Index,V22
from ExportExact import export


def s(rows='',bound=5):return f'V22SEED1\nbound {bound}\n{rows}'
def t(rows):return 'V22CERT1\n'+rows


class Controls(unittest.TestCase):
    def test_open_not_exported(self):
        i=Index();root=s('exact 3 2\n')
        i.ingest(root,t('split 13\nopen\nopen\n'))
        with self.assertRaisesRegex(ValueError,'no complete'):
            export(i,root)

    def test_known_checked_real_tree_and_cap(self):
        a=V22/'Certificates';root=(a/'Seven4222H166Seed.txt').read_text();tree=(a/'Seven4222H166.txt').read_text()
        i=Index();i.ingest(root,tree)
        with self.assertRaisesRegex(ValueError,'no complete'):
            export(i,root,max_nodes=2000)
        with self.assertRaisesRegex(ValueError,'depth limit'):
            export(i,root,max_depth=0)
        proof,res=export(i,root)
        self.assertTrue(res.proved)
        self.assertEqual(len(proof.splitlines())-1,2088)

    def test_two_open_inputs_have_a_closed_exact_union(self):
        from Verify import _arithmetic, _seed, _support
        root=s('exact 3 10\n',3)
        bound,state=_seed(root)
        self.assertEqual(len(list(_support(state,_arithmetic(state),13))),2)
        i=Index()
        self.assertFalse(i.ingest(root,t('support 13\nsize\nopen\n')).proved)
        self.assertFalse(i.ingest(root,t('support 13\nopen\nsize\n')).proved)
        self.assertFalse(i.completed_input_roots)
        self.assertEqual(export(i,root)[0],t('support 13\nsize\nsize\n'))

    def test_exact_child_overlap_is_not_a_projection(self):
        root=s('exact 3 10\n',3); i=Index();i.ingest(root,t('open\n'))
        i.ingest(s('exact 3 12\n',3),t('size\n'))
        with self.assertRaisesRegex(ValueError,'no complete'):
            export(i,root)
        i.ingest(root,t('size\n'))
        self.assertEqual(export(i,root)[0],t('size\n'))


if __name__=='__main__':unittest.main()
