import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import ColdAuditRun as c


class ColdAuditTests(unittest.TestCase):
    def test_containment(self):
        with TemporaryDirectory() as d:
            root=Path(d).resolve()
            (root/'inner').mkdir()
            (root/'test.json').write_text('{}',encoding='ascii')
            self.assertEqual(c.take(root,'test.json')[1],{})
            with self.assertRaises(ValueError):
                c.take(root/'inner','../test.json')

    def test_trace_must_bind_manifest(self):
        with TemporaryDirectory() as d:
            root=Path(d).resolve()
            (root/'Inputs.json').write_text(json.dumps({'commit':'abc'}),encoding='ascii')
            (root/'RunReceipt.json').write_text(json.dumps({'provenance':{}}),encoding='ascii')
            with patch.object(c,'baseline',side_effect=AssertionError('must fail before replay')):
                with self.assertRaisesRegex(ValueError,'manifest/receipt'):
                    c.audit(root)


if __name__=='__main__':
    unittest.main()
