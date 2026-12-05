"""Generate and cold-replay an f36 supplement from strict discovery checkpoints."""
import argparse
import json
from pathlib import Path
from subprocess import run
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
R6=HERE.parent/'Round6'
sys.path.insert(0,str(R6))
from F36Search import R3,R4,R5,OPEN,P,ROOT,C,B,child_domain,read,store
from SevenReplay import verify


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scratch',type=Path)
    p.add_argument('stages',nargs='+',help='look up each g using the first strict direct record, then a nonempty nested record')
    p.add_argument('--only',nargs='+',type=int,choices=OPEN)
    p.add_argument('--tag',default='Forest')
    a=p.parse_args()
    if not all(x.isalnum() for x in [*a.stages,a.tag]): p.error('invalid tags')
    s=a.scratch.resolve()
    if s==HERE.parent or HERE.parent in s.parents: p.error('scratch must be isolated from prior rounds')
    want={P} if P>=2**64 else set(); start=perf_counter(); ds,_=child_domain(ROOT,(19,),P)
    root={'pivot':P,'cases':{}}

    def tree(rows, n):
        if 'record' in n:
            n=n['record']
        if 'forest' in n:
            if not n['strict_hint']: return None
            f=n['forest']; v=C.Forest(C.State(rows),f['roots'],f['owners'],f['head']).lower()[0]
            assert v>B
            want.update(q for q in f['roots']+[q for q,z in f['owners']] if q>=2**64)
            return f
        q=n['pivot']; sub,t=child_domain(rows,(19,),q)
        assert (list(map(int,sub)),t)==(n['domain'],n['tail'])
        cases={h:f for h,v in n['cases'].items() if (f:=tree(sub[h],v)) is not None}
        if not cases: return None
        if q>=2**64: want.add(q)
        return {'pivot':q,'cases':cases}

    for g in a.only or OPEN:
        src=[s/f'F36G{g}{stage}.json' for stage in a.stages]
        for n in sorted((read(x) for x in src if x.exists()),key=lambda n:'record' not in n):
            assert n['first']==36 and n['second']==g and list(map(tuple,n['rows']))==ds[str(g)]
            t=tree(ds[str(g)],n)
            if t:
                root['cases'][str(g)]=t; break
    assert root['cases']
    books={}
    for path in [*R3.glob('SevenF*.json'),*R4.glob('CompulsoryF*.json'),*R4.glob('NearSevenF*.json'),*R5.glob('*F36.json'),*R6.glob('F36*.json'),*HERE.glob('AssistThirtySix*.json')]:
        x=read(path)
        if 'ecpp' in x: books.update({q:c for q,c in x['ecpp'].items() if int(q) in want})
    cache=s/f'F36{a.tag}ECPP.json'
    if cache.exists(): books.update({q:c for q,c in read(cache).items() if int(q) in want})
    need=sorted(want-set(map(int,books)))
    print('cases',list(root['cases']),'ECPP reused',len(books),'missing',len(need),flush=True)
    for i in range(0,len(need),24):
        batch=need[i:i+24]
        cp=run(['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),text=True,capture_output=True,timeout=180,check=True)
        chains=[json.loads(line) for line in cp.stdout.splitlines() if line.startswith('[')]
        assert [c[0][0] for c in chains]==batch,cp.stderr
        books.update({str(c[0][0]):c for c in chains});store(cache,books)
    pending=s/f'F36{a.tag}Pending.json';store(pending,{'key':[7,24],'first':36,'proof':root,'ecpp':books})
    receipt=verify(pending)
    store(HERE/f'AssistThirtySix{a.tag}.json',read(pending));store(HERE/f'AssistThirtySix{a.tag}Receipt.json',receipt)
    print('strict paths',len(receipt['strict_leaf_paths']),'raw open',len(receipt['open_paths']),'seconds',round(perf_counter()-start,3),flush=True)


if __name__=='__main__':
    main()
