"""Pack minimizing-witness search into a self-contained offline Round3 certificate."""
import argparse
from pathlib import Path
from subprocess import run
import json
import sys
from time import perf_counter

from SevenSearch import B,C,HERE,Q,Trial,child_domain,read,store
from SevenReplay import verify
def compact(rows,forest,min_block):
    """Greedily discard unreachable subtrees and chunks, then recheck the integer bound."""
    state=C.State(rows)
    roots,edges,head=(forest[k][:] if k!='head' else forest[k] for k in ('roots','owners','head'))

    def trim(rt,ed):
        live=set(rt); kept=[]
        for p,z in ed:
            if z in live:
                kept.append([p,z]); live.add(p)
        return kept

    def strict(rt,ed):
        return C.Forest(state,rt,ed,head).lower()[0]>B

    assert strict(roots,edges)
    for q in sorted(roots,key=lambda q:(q<2**64,q)):
        rt=[p for p in roots if p!=q]; ed=trim(rt,edges)
        if rt and strict(rt,ed):
            roots,edges=rt,ed
    width=max(min_block,len(edges)//2)
    while width>=min_block:
        i=0
        while i<len(edges):
            trial=trim(roots,edges[:i]+edges[i+width:])
            if strict(roots,trial):
                edges=trial
            else:
                i+=width
        width//=2
    assert strict(roots,edges)
    return {'roots':roots,'owners':edges,'head':head}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trial',type=Path)
    p.add_argument('first',type=int)
    p.add_argument('--gp',default='/home/storm/opt/p19-tools/usr/bin/gp')
    p.add_argument('--seconds',type=int,default=900)
    p.add_argument('--tag',default='')
    p.add_argument('--partial',action='store_true')
    p.add_argument('--min-block',type=int,default=16,help='stop compaction after unsuccessful greedy chunks of this order')
    args=p.parse_args()
    if (args.tag and not args.tag.isalnum()) or args.min_block<1:
        p.error('bad tag or minimum compaction block')
    t=perf_counter(); obj=read(args.trial)
    rec=obj['records'][str(args.first)]
    config=argparse.Namespace(**obj['config'])
    config.factor_source=[]; config.resume=False
    trial=Trial(config)
    rr=[(7,24),(Q,args.first)]
    want=set()

    def leaf(rows,node):
        forest=compact(rows,node['forest'],args.min_block)
        want.update(q for q in forest['roots']+[q for q,z in forest['owners']] if q>=2**64)
        return forest

    if rec.get('direct',{}).get('strict_hint'):
        tree=leaf(rr,rec['direct'])
    else:
        s=rec['split']; q=s['pivot']; ds,tail=child_domain(rr,(19,),q)
        assert tail==s['tail'] and list(map(int,ds))==s['domain']
        if q>=2**64:
            want.add(q)
        cases={}
        for g,rows in ds.items():
            node=s['cases'].get(g,{})
            if node.get('strict_hint'):
                cases[g]=leaf(rows,node)
                print(f'compacted f={args.first} g={g}: {len(cases[g]["owners"])} edges',flush=True)
            elif not args.partial:
                p.error(f'no strict hint for f={args.first} g={g}')
        if not cases:
            p.error('empty partial packet')
        tree={'pivot':q,'cases':cases}
    dest=HERE/f'SevenF{args.first}{args.tag}.json'; proofbook={}
    for q in sorted(want):
        if trial.certified(q):
            proofbook[str(q)]=trial.book[q]
    cachepath=HERE/f'SevenECPPF{args.first}{args.tag}.json'
    cached=read(cachepath) if cachepath.exists() else {}
    proofbook.update({str(q):cached[str(q)] for q in want if str(q) in cached})
    missing=sorted(want-set(map(int,proofbook)))
    print(f'pack {args.first} ECPP cached={len(proofbook)} missing={len(missing)} wall={perf_counter()-t:.2f}s',flush=True)
    for i in range(0,len(missing),12):
        batch=missing[i:i+12]
        cp=run(['wsl','-d','Ubuntu','--',args.gp,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),text=True,capture_output=True,timeout=args.seconds,check=True)
        chains=[json.loads(line) for line in cp.stdout.splitlines() if line.startswith('[')]
        assert [c[0][0] for c in chains]==batch,cp.stderr
        for c in chains:
            proofbook[str(c[0][0])]=cached[str(c[0][0])]=c
        store(cachepath,cached)
        print(f'ECPP {i+len(batch)}/{len(missing)} wall={perf_counter()-t:.2f}s',flush=True)
    assert set(map(int,proofbook))==want
    temp=dest.with_name(dest.stem+'Pending.json')
    store(temp,{'key':[7,24],'first':args.first,'proof':tree,'ecpp':proofbook})
    cert=verify(temp)
    req=cert['new_complete']==[args.first] or args.partial
    if not req:
        raise ValueError('uncovered first fibre')
    temp.replace(dest)
    store(dest.with_name(f'{dest.stem}Receipt.json'),cert)
    print(f'{dest.name} verified, whole={cert["new_complete"]} open={cert["open_paths"]} wall={perf_counter()-t:.2f}s',flush=True)


if __name__=='__main__':
    main()
