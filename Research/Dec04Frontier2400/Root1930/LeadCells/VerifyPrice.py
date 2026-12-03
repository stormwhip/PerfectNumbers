"""Cold replay of the pair-price and compulsory-owner portfolios, including exact overlaps."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from PairedPrice import check
from OwnerReserve import price
from Check import run as trees

PAIR={1:[78,88],12:[100,102,112],18:[33,37,60,66,70,72,78,84,88,100]}

def run():
    if not __debug__:raise ValueError('assertions required')
    tree=trees();ts={(r['f'],r['h']) for r in tree['closed']};initial=ts|{(f,h) for f,hs in tree['remaining'].items() for h in hs};assert len(initial)==118
    ps=set(); os=set(); info=[]
    for f,hs in PAIR.items():
        for h in hs:
            r=check(f,h);assert r['closed'] and (f,h) in initial;ps.add((f,h));info.append(r)
    for record in json.loads((HERE/'OwnerCases.json').read_bytes()):
        f,h=record['f'],record['h'];r=price(f,h,list(map(int,record['owners'])));assert r['closed'] and r['owners']==record['owners'] and (f,h) in initial-ps-os;os.add((f,h));info.append(r)
    assert len(ps)==15 and len(os)==7 and ts&ps=={(18,37),(18,84),(18,100)} and not ts&os
    left=initial-(ts|ps|os)
    return dict(cells=info,union=sorted(ts|ps|os),remaining={f:sorted(h for g,h in left if g==f) for f in (1,2,12,18)})
if __name__=='__main__':print(json.dumps(run(),indent=1))
