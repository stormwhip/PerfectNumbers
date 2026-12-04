"""Independent compact whole second-cell closure: no candidate q scans or GMP."""
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
import subprocess
from Emitter48Topup import verify,V


def run(script,*args):
    return json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(C/script),*args],text=True))


def verify_cell():
    assert __debug__
    owners=list(map(int,json.loads((C/'LinearOwners.json').read_bytes())['48']))
    assert set(owners)==set(V.POOL)
    check=run('Linear.py','48')
    assert check['nonlinear_floor']>=2401 and check['linear_internal_floor']>=2401
    lin={tuple(z[:2]) for z in check['surviving_linear_pairs'] if z[3]}
    assert not check['internal_after'] and len(lin)==241
    initial=V.cols(run('Exterior48.py','--check','--windows'))
    assert len(initial)==204 and initial.keys()<=lin
    plain,matched,_=V.solve(V.POOL)
    assert plain==initial and matched.keys()<=plain.keys()
    assert all(plain[k][0]<=a<=b<=plain[k][1] for k,(a,b) in matched.items())
    bigger,exact,_=V.solve(V.POOL+V.EXTRA)
    assert len(exact)==150 and exact.keys()<=bigger.keys()<=initial.keys()
    assert all(k in matched and matched[k][0]<=a<=b<=matched[k][1] for k,(a,b) in exact.items())
    reserve=V.project(exact)
    assert reserve['remaining']==37 and reserve['named_coordinates']==0
    out=verify(full=reserve)
    assert out['closed'] and out['checked']==reserve['remaining']
    assert {tuple(s['scope']) for s in out['cells']}==V.cols(reserve).keys()
    return {'scope':[18,48],'reduction':[len(lin),len(initial),len(exact),len(out['cells']),0],
            'interior_and_nonlinear_floors':[check['linear_internal_floor'],check['nonlinear_floor']],
            'shapes':sum(s['shapes'] for s in out['cells']),'lifted_classes':sum(s['tested_crt_classes'] for s in out['cells']),
            'checked':out['cells'],'closed':True}

if __name__=='__main__':
    result=verify_cell()
    if '--check' in sys.argv:
        assert json.loads(json.dumps(result))==json.loads((C/'Close48Receipt.json').read_bytes())
    print(json.dumps(result,indent=2))
