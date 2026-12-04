"""Classify verified V22 open states; this does not assert the states are realizable."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Abundance import guards
from Domain import BASE, R, heights, registry

if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('h',type=int)
    cli.add_argument('tree',type=Path)
    cli.add_argument('--abundance-bans',action='store_true')
    args=cli.parse_args()
    assert args.h in heights()
    seed=R.seed(12,args.h)
    if args.abundance_bans:
        seed+=''.join(f'ban {p}\n' for p in guards(args.h))
    counts=Counter()
    obstacles=[]
    def take(line,depth,state):
        a=R.Verify._arithmetic(state)
        fixed=dict(state.exact)
        largest=R.B//(a.x*a.d)
        counts['Euler-fixed' if state.euler else 'Euler-vacant']+=1
        for p in BASE:
            counts[f'{p}-exact' if p in fixed else f'{p}-unassigned']+=1
        counts[f'free-100d:{(len(str(largest))-1)//100}']+=1
        obstacles.append(dict(line=line,depth=depth,free_floor=len(str(largest))-1,rows=state.exact,
                              present=sorted(state.present),bans=len(state.ban)))
    z=R.Verify.verify_summary(seed,args.tree.read_text(encoding='ascii'),registry=registry(),collect_open=False,open_selector=take)
    print(json.dumps(dict(closed=z.closed_leaves,open=z.open_leaves,counts=dict(counts),most_headroom=sorted(obstacles,key=lambda x:-x['free_floor'])[:3])))
