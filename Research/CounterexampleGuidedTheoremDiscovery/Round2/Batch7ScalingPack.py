"""Discovery-only: compact a successful scaling trial and embed its validated ECPP chains."""
import argparse
from functools import cache
import json
from pathlib import Path
from subprocess import run
import sys

from Batch7Scaling import B, C, HERE, Q, ROOT, PrimeRegistry, require
from Batch7ScalingReplay import verify


def compact(rows, forest):
    st=C.State(rows)
    rt=forest['roots'][:]; ed=forest['owners'][:]; head=forest['head']

    def trim(roots, edges):
        live=set(roots); kept=[]
        for p,z in edges:
            if z in live:
                kept.append([p,z]); live.add(p)
        return kept

    def bound(roots, edges):
        return C.Forest(st,roots,edges,head).lower()[0]

    require(bound(rt,ed)>B,'input candidate is not strict')
    for q in sorted(rt,key=lambda q:(q<2**64,q)):
        roots=[p for p in rt if p!=q]; edges=trim(roots,ed)
        if bound(roots,edges)>B:
            rt,ed=roots,edges
    # Group deletion first; the bound need not be monotone in the graph.
    width=max(1,len(ed)//2)
    while width:
        i=0
        while i<len(ed):
            cut=set(p for p,z in ed[i:i+width]); trial=trim(rt,[e for e in ed if e[0] not in cut])
            if bound(rt,trial)>B:
                ed=trial
            else:
                i+=width
        width//=2
    require(bound(rt,ed)>B,'compaction lost strictness')
    return {'roots':rt,'owners':ed,'head':head}


def make_book(local):
    sys.path.insert(0, str(ROOT.parent/'LowKeys'))
    from Donors import donors, data
    from Replay import DONOR
    book={} if local else donors()[2]
    if not local:
        book.update({int(q):c for q,c in data(DONOR)['ecpp'].items()})
    for p in sorted(ROOT.glob('Forest*.json')) + [ROOT/'Novel'/f'Split{f}.json' for f in (16,28,78,82)]:
        book.update({int(q):c for q,c in json.loads(p.read_bytes()).get('ecpp',{}).items()})
    return book


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trial',type=Path)
    p.add_argument('first',type=int)
    p.add_argument('--gp',default='/home/storm/opt/p19-tools/usr/bin/gp')
    args=p.parse_args()
    f=args.first
    trial=json.loads(args.trial.read_bytes()); record=trial['records'][str(f)]
    rows=[(7,24),(Q,f)]
    book=make_book(trial['config']['local'])
    want=set()

    def leaf(rr, candidate):
        forest=compact(rr,candidate)
        want.update(p for p in forest['roots']+[q for q,z in forest['owners']] if p>=2**64)
        return forest

    if 'candidate' in record:
        proof=leaf(rows,record['candidate'])
    else:
        from Batch7Scaling import child_domain
        s=record['split']; q=s['pivot']['q']
        ds,_=child_domain(rows,(19,),q)
        require(ds.keys()==s['cases'].keys() and all('candidate' in a for a in s['cases'].values()),'not a full split candidate')
        if q>=2**64:
            want.add(q)
        proof={'pivot':q,'cases':{g:leaf(rr,s['cases'][g]['candidate']) for g,rr in ds.items()}}
    ecpp={}
    missing=[]
    for q in sorted(want):
        try:
            require(q in book and PrimeRegistry({str(q):book[q]})(q),'missing registry subject')
            ecpp[str(q)]=book[q]
        except (AssertionError,ValueError):
            missing.append(q)
    if missing:
        cp=run(['wsl','-d','Ubuntu','--',args.gp,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in missing),text=True,capture_output=True,timeout=180,check=True)
        for line in cp.stdout.splitlines():
            chain=json.loads(line)
            ecpp[str(chain[0][0])]=chain
    require(set(map(int,ecpp))==want,'ECPP subject mismatch')
    out=HERE/f'Batch7ScalingF{f}.json'
    out.write_bytes((json.dumps({'key':[7,24],'first':f,'proof':proof,'ecpp':ecpp},indent=2)+'\n').encode('ascii'))
    receipt=verify(out)
    (HERE/f'Batch7ScalingF{f}Receipt.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode('ascii'))
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    main()
