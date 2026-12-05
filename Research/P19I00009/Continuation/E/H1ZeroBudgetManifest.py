"""Exact counts and labels of the bounded no-three optional-budget batches."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1ZeroBudget as Z


def manifest():
    # Receipt rows are independently re-computed by H1ZeroBudget --all-frozen --cold.
    assert __debug__
    fs=Z.live_scope()
    checks=(tuple((r[0],True) for r in Z.EXPECTED),
            tuple((e,b) for e,_,b in Z.EXPECTED_BOTH),
            tuple((e,True) for e,_ in Z.EXPECTED_HIGH),
            tuple((e,b) for e,_,b in Z.EXPECTED_MID),
            tuple((e,True) for e,_ in Z.EXPECTED_NEXT))
    assert tuple(e for e,_ in checks[-1])==Z.next_high(fs)
    selected=tuple(e for rows in checks for e,b in rows)
    assert len(selected)==len(set(selected))==65 and set(selected)<=fs.keys()
    cut=sorted(e for rows in checks for e,b in rows if b)
    tested_open=sorted(set(selected)-set(cut))
    not_tested=sorted(fs.keys()-set(selected))
    remain=sorted(set(tested_open)|set(not_tested))
    assert (len(cut),len(tested_open),len(not_tested),len(remain))==(57,8,264,272)
    return dict(scope=[18,1,0],axis='v5',before=len(fs),selected=sorted(selected),closed=cut,
                tested_open=tested_open,not_tested=not_tested,remaining=remain)


if __name__=='__main__':
    print(json.dumps(manifest(),sort_keys=True,separators=(',',':')))
