"""Exact nested h72 exponent two: named/free/interior role census."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child2 import authenticated_state
from H72V4Named import compute as named
from H72V4Free import compute as free
from H72V4Interior import compute as interior


def run():
    assert __debug__
    state=authenticated_state()
    n=named(state=state); f=free(state=state); i=interior(state=state)
    assert not n['linear_named_exterior_open'] and f['free_role_excluded']
    assert i['interior_open']==7 and i['windows_sha256']=='746d018330f6597cad14e9699efc684d9386b1f827dbfd065626f0c6d1595ddb'
    return dict(scope=[12,72,2,40043070799,2],named_exterior=0,free_exterior=0,
                interior_count=i['interior_open'],interior_digest=i['windows_sha256'],interior_rows=i['rows'],closed=False)


if __name__=='__main__':print(json.dumps(run(),sort_keys=True,separators=(',',':')))
