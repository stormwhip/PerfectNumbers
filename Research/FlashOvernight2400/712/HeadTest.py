"""Head/tail sensitivity: replay saved growth states at larger head values."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from CheckCell import *


def test_heads(name, heads):
    rec = json.loads(Path(name).read_bytes())
    # reuse replay with modified head
    for hd in heads:
        r = dict(rec)
        r['head'] = hd
        try:
            lb, info = replay(r)
            print(name.split('\\')[-1], 'head', hd, info, flush=True)
        except Exception as ex:
            print(name, 'head', hd, 'FAIL', type(ex).__name__, str(ex)[:100], flush=True)


if __name__ == '__main__':
    assert __debug__
    for name in sys.argv[1:]:
        test_heads(name, (192, 256, 384))
