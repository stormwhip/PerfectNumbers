"""Cold proof of the entire h42 L=5 prefix by exact abundance and fixed-Euler price."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Five import branch,P
from H42FiveBank import run

EXPECT=[2,4,6,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,46]
BY_BAN=[4,6,10,14,20,22,24,32,34,36,40]
BY_BANK=[2,12,16,18,28,30,38,42]

def check():
    assert __debug__
    rows,q,sp,ban,remaining=branch()
    assert rows[3]==2 and sp['spectrum']==EXPECT and sp['first_unaffordable']==96
    assert [h for h,_ in ban]==BY_BAN and remaining==[*BY_BANK,46]
    bounds={}
    for h in remaining:
        # Q2 is cheap with the exact ban filters; using the fourth target
        # provides the already verified substantial margin there and at Q12.
        z=run(h,narrow=h not in (2,12));assert z['closed']
        if h==46:assert z['why']=='abundance'
        else:
            assert z['why']=='fixed_euler' and z['floor']>=2400
            bounds[h]=z['floor']
        print(json.dumps(z),flush=True)
    return dict(scope=[12,42,P,5],forced={3:2},split=sp,banned_factor=ban,bank_floors=bounds,
                abundance_closed=[46],remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check']
    print(json.dumps(check()),flush=True)
