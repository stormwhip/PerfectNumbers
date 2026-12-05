"""Exact scout: forced fixed Euler return and support on f2:g1 (no closure asserted)."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round4'))
from LowSeven import B,C,PIVOTS,Q,child_domain,over_two,sig


def replay():
    assert __debug__
    p=PIVOTS[2]
    pre=[(7,24),(Q,2)]
    ds,tail=child_domain(pre,(19,),p)
    rows=ds['1']
    factors=(17,47,263,229,2551,2801)
    assert all(C.pc.prime64(q) for q in factors)
    st=C.State(rows)
    assert st.fixed_euler and all(st.D%q==0 for q in factors)
    minima=[(q,2) for q in factors]
    bans=[q for q in (3,5,11,13) if over_two([*rows,*minima,(q,2)])]
    axes={}
    for q in factors:
        vals,t=child_domain(rows,(19,),q)
        axes[str(q)]={'size':len(vals),'strict_tail':t}
    return {'key':[7,24],'path':[2,1],'second_bare_tail':tail,'forced_ordinary':list(factors),
            'abundance_bans':bans,'domain_widths':axes,'closed':False}


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
