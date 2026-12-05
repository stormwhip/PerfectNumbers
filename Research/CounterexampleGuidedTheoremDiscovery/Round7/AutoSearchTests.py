"""Unit checks for the autonomous discovery boundary and generic prefix handling."""
import argparse
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from AutoSearch import C,Q,CleanTrial,exact_children,parse_frontier,subjects,wrap


class SearchTests(unittest.TestCase):
    def report(self):
        return {'key':[7,24],'bound_exponent':2400,'forbidden':[19],
                'remaining':[2,4], 'fibres':{'4':{'whole_first':False,'open_paths':[[]]}}}

    def test_unseeded(self):
        trial=CleanTrial(argparse.Namespace())
        self.assertFalse(trial.book)
        self.assertFalse(trial.factbook)
        self.assertFalse(trial.adj)
        self.assertEqual(min(trial.labels),3)
        self.assertLess(max(trial.labels),30000)

    def test_exact_paths(self):
        r=self.report()
        self.assertEqual([(f,p) for f,p,_,_ in parse_frontier(r)],[(2,()),(4,())])
        rows=[(7,24),(Q,4)]
        q=191484985315002507059575003306297215866032107812407901
        self.assertEqual(C.State(rows).D%q,0)
        ds,_=exact_children(tuple(rows),q)
        h=next(iter(ds))
        r['fibres']['4']['open_paths']=[[[q,int(h)]]]
        self.assertEqual(parse_frontier(r)[1][2],ds[h])
        r['fibres']['4']['open_paths']=[[ [q,int(h)] ],[]]
        with self.assertRaisesRegex(ValueError,'antichain'):
            parse_frontier(r)

    def test_wrap_and_subjects(self):
        q=191484985315002507059575003306297215866032107812407901
        p=4272842480606632570224757
        proto={'forest':{'roots':[p,2801],'owners':[],'head':64},'absent':[3]}
        tree=wrap(((q,2),(2801,4)),proto)
        self.assertEqual(tree['cases']['2']['cases']['4'],proto)
        self.assertEqual(list(subjects(tree)),[q,p])


if __name__=='__main__':
    unittest.main()
