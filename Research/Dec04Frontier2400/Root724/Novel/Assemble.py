"""Discovery-only compacting and ECPP assembly. See Check.py for acceptance."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from Replay import C,B,Q  # noqa: E402


def compact(state, row):
    roots, head = sorted(row['roots']), row['head']
    hints = dict(row['owners'])
    kids = defaultdict(list)
    for q,p in hints.items():
        kids[p].append(q)
    selected = set()
    for i in range(150):
        edges = sorted((q,hints[q]) for q in selected)
        forest = C.Forest(state,roots,edges,head,record=True)
        m,e = forest.lower()
        if m>B:
            return {'roots':roots,'owners':edges,'head':head}
        add = set()
        for p,f,_ in forest.witness(e):
            s = C.sig_odd(p,f)
            add.update(q for q in kids[p] if s%q==0)
        if not add-selected:
            break
        selected |= add
    edges = sorted(hints.items())
    if C.Forest(state,roots,edges,head).lower()[0]<=B:
        raise ValueError('discovery no longer exceeds bound')
    return {'roots':roots,'owners':edges,'head':head}


def main():
    sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('fs',nargs='+',type=int)
    a.add_argument('--finish',action='store_true')
    args=a.parse_args()
    work=HERE/'Work'
    if args.finish:
        all_chains={}
        for src in work.glob('*.ecpp'):
            for line in src.read_text().splitlines():
                chain=json.loads(line)
                if isinstance(chain,list) and chain:
                    all_chains[str(chain[0][0])]=chain
        for f in args.fs:
            packet=json.loads((work/f'compact{f}.json').read_bytes())
            for q in packet.pop('missing'):
                packet['ecpp'][str(q)]=all_chains[str(q)]
            (HERE/f'Split{f}.json').write_text(json.dumps(packet,indent=2)+'\n',encoding='ascii')
        return
    sys.path.insert(0, str(HERE.parent.parent/'LowKeys'))
    from Donors import donors
    _,_,library=donors()
    for f in args.fs:
        matches=list(work.glob(f'p{f}-*.json'))
        if len(matches)!=1:
            raise ValueError(f'expected one probe report for {f}')
        obj=json.loads(matches[0].read_bytes()); q=obj['pivot']
        cases={}; labels={q}
        for row in obj['records']:
            if row['strict_hint']:
                g=row['g']; st=C.State([(7,24),(Q,f),(q,g)])
                leaf=compact(st,row)
                cases[str(g)]=leaf
                labels.update(leaf['roots'])
                labels.update(p for p,_ in leaf['owners'])
                print(f,g,len(leaf['roots']),len(leaf['owners']),flush=True)
        if not cases:
            continue
        if len(labels)>4000:
            raise ValueError('uncompacted evidence too large')
        chains={str(p):library[p] for p in labels if p>=2**64 and p in library}
        missing=sorted(p for p in labels if p>=2**64 and str(p) not in chains)
        print(f,len(cases),len(chains),len(missing),flush=True)
        pack={'first':f,'pivot':q,'cases':cases,'ecpp':chains,'missing':missing}
        (work/f'compact{f}.json').write_text(json.dumps(pack),encoding='ascii')
        (work/f'cert{f}.gp').write_text(''.join(f'print(primecert({p}))\n' for p in missing)+'quit\n',encoding='ascii')


if __name__=='__main__':
    main()
