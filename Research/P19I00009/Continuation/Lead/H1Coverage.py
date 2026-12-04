"""Replay the joint-price sieve and regenerate its complete height complement."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from H1JointPrice import CAP, evaluate, sieve, tree
from H1F18 import run as parent
from H1Ordinary5 import run as owner5


def verify():
    assert __debug__
    base=parent()
    assert base['scope']==[18,1] and base['v3_open']==sorted(set(base['v3_open']))
    ps=sieve(CAP); root=tree(ps)
    stages=[]
    live=base['v3_open']
    for cutoff,weight in [(1601,3),(1601,4)]:
        rows=[evaluate(h,base,cutoff,weight,ps,root) for h in live]
        assert [r['scope'] for r in rows]==[[18,1,h] for h in live]
        cuts=[r for r in rows if r['closed']]
        live=[r['scope'][-1] for r in rows if not r['closed']]
        stages.append({'cutoff':cutoff,'weight':weight,'closed':cuts,'open':live})
    assert live==[0,6,12,16,18,28,30,36,40,42,46,48,52,58,60,66]
    all_cuts=[r['scope'][-1] for s in stages for r in s['closed']]
    five=owner5((28,40))
    assert [r['scope'] for r in five]==[[18,1,28],[18,1,40]] and all(not r['open'] for r in five)
    assert {28,40} <= set(live)
    live=[h for h in live if h not in (28,40)]
    all_cuts.extend([28,40])
    assert len(all_cuts)==len(set(all_cuts)) and set(all_cuts).isdisjoint(live)
    assert set(all_cuts)|set(live)==set(base['v3_open'])
    return dict(scope=[18,1],split='v3',initial=base['v3_open'],tail=base['v3_tail'],
                removed=sorted(all_cuts),open=live,stages=stages,
                owner5=[dict(scope=r['scope'],tail=r['tail'],by_rule={k:len(v) for k,v in r['cuts'].items()}) for r in five],
                whole_cell_closed=False)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',type=Path)
    opts=cli.parse_args()
    z=verify()
    if opts.check:assert z==json.loads(opts.check.read_bytes())
    print(json.dumps(z,indent=2,sort_keys=True))


if __name__=='__main__':
    main()
