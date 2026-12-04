"""Add bounded dual-market batches to the frozen 252-leaf v5 complement."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroNext import cover, high, price

# Coordinates are bound to deterministic rank windows in the original 264
# previously untouched leaves; the replay authenticates individual cuts.
BATCHES=((17,((530,2523,True),(540,2506,True),(494,2675,True),(512,2583,True),(534,2508,True),
              (532,2488,True),(526,2518,True),(528,2501,True),(518,2525,True),(522,2489,True),
              (520,2479,True),(516,2477,True),(506,2511,True),(514,2536,True),(510,2505,True),
              (508,2498,True),(504,2510,True),(482,2565,True),(478,2469,True),(472,2446,True))),
         (37,((470,2503,True),(468,2487,True),(466,2467,True),(440,2554,True),(462,2457,True),
              (460,2437,True),(452,2488,True),(428,2449,True),(456,2451,True),(450,2430,True),
              (434,2533,True),(404,2604,True),(446,2434,True),(444,2474,True),(448,2429,True),
              (424,2481,True),(442,2425,True),(436,2469,True),(438,2422,True),(422,2426,True))),
         (57,((432,2435,True),(430,2446,True),(426,2454,True),(416,2428,True),(420,2409,True),
              (418,2414,True),(398,2512,True),(414,2431,True),(412,2421,True),(410,2449,True),
              (406,2422,True),(374,2509,True),(408,2416,True),(384,2499,True),(402,2422,True),
              (400,2395,False),(390,2440,True),(394,2403,True),(386,2458,True),(392,2403,True))))


def manifest(check=False):
    assert __debug__
    old=cover()['remaining']; parent=set(old)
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
    assert (len(parent),len(selected),len(closed),len(parent-closed))==(252,60,59,193)
    assert tested_open=={400}
    return dict(scope=[18,1,0],axis='v5',parent=old,selected=sorted(selected),closed=sorted(closed),
                tested_open=sorted(tested_open),not_tested=sorted(parent-selected),remaining=sorted(parent-closed))


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    x=a.parse_args()
    print(json.dumps(manifest(x.check),sort_keys=True,separators=(',',':')))
