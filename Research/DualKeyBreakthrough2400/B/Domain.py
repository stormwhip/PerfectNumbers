"""Enumerate inherited coordinate projections (not a claim of joint realizability)."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parents[1]/'Conserved2400/D';sys.path.insert(0,str(OLD))
import Transfer

def run():
    Q, mass, crt=Transfer.final();dom={(i,j) for i in range(1,269) for j in range(1,102)};rej=set(mass)|set(crt)
    assert len(rej)==2251
    out={'frozen':'32fec6a0','q_upper':Q,'alpha_1_double_remaining_frozen':sorted(dom-rej),'high_double_remaining_combined':json.loads((HERE/'Rebate.json').read_bytes())['remaining_by_exact_alpha'],'high_axis_envelope':[(i,0) for i in range(1,22)]+[(0,j) for j in range(1,10)],'positive_axis_alpha1_envelope':[(i,0) for i in range(1,269) if 2*31**i-1<=Q]+[(0,j) for j in range(1,102) if 2*3229**j-1<=Q],'origin':[(0,0)]}
    if '--emit' in sys.argv:print(json.dumps(out,separators=(',',':')))
    else:print({k:len(v) for k,v in out.items() if isinstance(v,(list,dict))})
if __name__=='__main__':assert __debug__;run()
