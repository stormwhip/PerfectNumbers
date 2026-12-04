"""Additive bounded exact dual-market continuation after the frozen 193 leaves."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroNext import high, price
from H1ZeroExtend import manifest as parent_manifest

# Frozen independently replayable rows: (rank offset, (v5, floor, strict)).
BATCHES=((77,((396,2393,False),(388,2408,True),(368,2449,True),(380,2387,False),(356,2503,True),
              (382,2383,False),(376,2400,True),(350,2433,True),(378,2405,True),(362,2415,True),
              (344,2560,True),(370,2415,True),(372,2389,False),(364,2389,False),(366,2372,False),
              (360,2400,True),(314,2644,True),(358,2372,False),(354,2389,False),(352,2383,False))),)


def manifest(check=False):
    assert __debug__
    old=parent_manifest()['remaining']; parent=set(old)
    assert len(parent)==len(old)==193
    selected=set(); closed=set(); tested_open=set()
    for offset,rows in BATCHES:
        es=high(offset,len(rows)); labels={e for e,_,_ in rows}
        assert es==tuple(e for e,_,_ in rows) and labels<=parent and not labels&selected
        if check:
            z=price(es)
            assert z['scope']==[18,1,0] and z['prior']==272 and z['census']==2714
            assert tuple((r['v5'],r['floor'],r['closed']) for r in z['rows'])==rows
        selected|=labels; closed.update(e for e,_,c in rows if c); tested_open.update(e for e,_,c in rows if not c)
    assert not closed&tested_open and closed|tested_open==selected
    return dict(scope=[18,1,0],axis='v5',parent=old,selected=sorted(selected),closed=sorted(closed),
                tested_open=sorted(tested_open),not_tested=sorted(parent-selected),remaining=sorted(parent-closed))


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    x=a.parse_args()
    print(json.dumps(manifest(x.check),sort_keys=True,separators=(',',':')))
