"""Exact mandatory-five child cover for positive-three heights."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1JointPrice import CAP,F,price,sieve,tree
from H1Ordinary5 import run as spectra
from H1F18 import run as parent


PILOT_HEIGHTS=(6,12,16,18,30,36,42,46,48,52,58,60,66)


def run(heights, cutoffs=(701,1201,1601)):
    assert __debug__ and len(set(heights))==len(heights) and set(heights)<=set(PILOT_HEIGHTS)
    ps=sieve(CAP); rt=tree(ps)
    p=parent(); bans=tuple(p['conditional_bans'])
    results=[]
    for row in spectra(heights):
        assert row['scope'][:2]==[18,1] and row['owner']==5
        h=row['scope'][-1]; rn={**F,3:h}
        left=[]; cut=[]
        for e in row['open']:
            extra={10:(12207031,),12:(305175781,)}.get(e,())
            floor=-1
            for cutoff in cutoffs:
                a=price({**rn,5:e},cutoff,ps,rt,bans,4,extra=extra)
                if a['closed']:
                    cut.append([e,cutoff]); break
                floor=max(floor,a['floor_log10_lower'])
            else:
                left.append([e,floor])
        cut_es={e for e,_ in cut}
        assert cut_es.isdisjoint(e for e,_ in left) and sorted(list(cut_es)+[e for e,_ in left])==row['open']
        z={'scope':[18,1,h],'owner':5,'tail':row['tail'],'prior':len(row['open']),
           'cut':cut,'remaining':left,'closed':not left}
        results.append(z)
    return results


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('h',type=int,nargs='+'); ap.add_argument('--cutoffs',type=int,nargs='+',default=(701,1201,1601))
    ap.add_argument('--check',type=Path)
    a=ap.parse_args(); z=run(a.h,tuple(a.cutoffs))
    if a.check: assert z==json.loads(a.check.read_bytes())
    if a.h==[66] and tuple(a.cutoffs)==(701,):
        assert len(z)==1 and z[0]['scope']==[18,1,66] and z[0]['prior']==168
        assert z[0]['tail']==1308 and z[0]['closed'] and not z[0]['remaining']
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
