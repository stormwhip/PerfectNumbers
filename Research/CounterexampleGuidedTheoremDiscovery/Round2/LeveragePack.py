"""Optional discovery packing: prune candidates and obtain PARI ECPP chains."""
import argparse
import json
from subprocess import run
from LeverageGrow import B, C, HERE


def pack(gp, full):
    def compact(r):
        s=C.State(r['rows']); roots=list(r['roots']); owners=list(r['owners']); h=r['head']
        def lower(rt, es):
            return C.Forest(s,rt,es,h).lower()[0]
        def trim(rt, es):
            live=set(rt); kept=[]
            for p,z in es:
                if z in live:
                    kept.append([p,z]); live.add(p)
            return kept
        for q in sorted(roots,key=lambda q:(q<2**64,q)):
            rr=[p for p in roots if p!=q]; ee=trim(rr,owners)
            if lower(rr,ee)>B:
                roots,owners=rr,ee
        for q,_ in reversed(owners[:]):
            ee=trim(roots,[e for e in owners if e[0]!=q])
            if lower(roots,ee)>B:
                owners=ee
        if lower(roots,owners)<=B:
            raise ValueError('not strict')
        return {'roots':roots,'owners':owners,'head':h}
    def src(k,p):
        return json.loads((HERE/f'LeverageGrow{k}Pivot{p}.json').read_bytes())
    direct={str(k):compact(src(k,None)['direct']) for k in (2,4,12,16)}
    final={k:compact(r) for k,r in src(18,2801).items()}
    groups={'direct':direct,'final':final}
    if full:
        groups.update(two={k:compact(r) for k,r in src('E2',161233).items()},
                      six={k:compact(r) for k,r in src('E6',2801).items()})
    want=sorted({q for group in groups.values() for r in group.values()
                 for q in r['roots']+[p for p,z in r['owners']] if q>=2**64})
    print('ECPP subjects', len(want), 'digit lengths', [len(str(q)) for q in want], flush=True)
    result=run(['wsl','-d','Ubuntu','--',gp,'-fq','-s','128M'],input='default(nbthreads,1);\n'+
               ''.join(f'print(primecert({q}));\n' for q in want),text=True,capture_output=True,check=True)
    ecpp={}
    for line in result.stdout.splitlines():
        chain=json.loads(line)
        ecpp[str(chain[0][0])]=chain
    if set(map(int,ecpp)) != set(want):
        raise ValueError(result.stderr)
    stem='Leverage7FullCertificate.json' if full else 'Leverage7Certificate.json'
    (HERE/stem).write_text(json.dumps({**groups,'ecpp':ecpp},indent=2)+'\n', encoding='ascii')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('gp',help='WSL path to the PARI/GP executable')
    ap.add_argument('--full',action='store_true')
    a=ap.parse_args()
    pack(a.gp,a.full)
