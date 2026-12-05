from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from ResumeFrontier import plan


class ResumeTests(unittest.TestCase):
    def test_unattempted_whole_and_exact_partial(self):
        src={'trace_consistent':True,'key':[7,24],'forbidden':[19],'bound_exponent':2400,
             'remaining':[2,8], 'algorithm_source':'a',
             'fibres':{8:{'whole_first':False,'open_paths':[[(31,2)]]},
                       6:{'whole_first':True,'open_paths':[]}}}
        r=plan(src)
        self.assertEqual(r['fibres']['2']['open_paths'],[[]])
        self.assertEqual(r['fibres']['8']['open_paths'],[[(31,2)]])
        self.assertNotIn('6',r['fibres'])
        src['trace_consistent']=False
        with self.assertRaises(ValueError):
            plan(src)


if __name__=='__main__':
    unittest.main()
