"""Pack g16 nested leaves, leaving arithmetic contradictions to cold replay."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from subprocess import run
import sys
from AssistEighteenPack import compact
from AssistEighteenHighSplit import HERE,Z,rows_at,child_domain,read,store,Trial
from AssistEighteenHighReplay import replay


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('tags',nargs='+');p.add_argument('--out',default='');a=p.parse_args()
    assert all(tag.isalnum() for tag in a.tags) and (not a.out or a.out.isalnum())
    seeds={}
    for tag in a.tags: seeds.update(read(HERE/f'AssistEighteenHigh{tag}.json'))
    raw=read(HERE.parent/'Round4/CompulsoryF18.json'); base=rows_at('16'); p=raw['proof']['pivot']
    children,_=child_domain(base,(19,),Z); cases={}; want={p}
    for h,rows in children.items():
        rec=seeds.get(h,{})
        if not rec.get('strict'): continue
        assert [list(r) for r in rows]==rec['rows']
        f=compact(rows,rec); cases[h]={'absent':rec['absent'],'forest':f} if rec['absent'] else f
        want.update(q for q in f['roots']+[q for q,z in f['owners']] if q>=2**64)
        print('compacted',h,len(f['owners']),flush=True)
    cfg=argparse.Namespace(donors=False,no_bank=True,resume=False,tag='HighPack',factor_source=[])
    t=Trial(cfg); cache=HERE/'AssistEighteenHighEcpp.json'; book=read(cache) if cache.exists() else {}
    book.update({str(q):raw['ecpp'][str(q)] for q in want if str(q) in raw['ecpp']})
    book.update({str(q):t.book[q] for q in want if t.certified(q)})
    missing=sorted(want-set(map(int,book))); print('ECPP',len(want),'missing',len(missing),flush=True)
    def prove(batch):
        cmd=['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']
        cp=run(cmd,input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),text=True,capture_output=True,timeout=300,check=True)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]; assert [c[0][0] for c in chains]==batch,cp.stderr
        return {str(c[0][0]):c for c in chains}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(prove,reversed([missing[i:i+8] for i in range(0,len(missing),8)])):
            book.update(result);store(cache,book)
    stem=f'AssistEighteenHigh{a.out}'
    dest=HERE/f'{stem}Packet.json'
    store(dest,{'key':[7,24],'first':18,'proof':{'pivot':p,'cases':{'16':{'pivot':Z,'cases':cases}}},
                'ecpp':{str(q):book[str(q)] for q in sorted(want)}})
    data=replay(dest);store(HERE/f'{stem}Receipt.json',data)
    print('g16 complete',data['g16_complete'], 'forest leaves',len(data['strict_leaf_paths']), 'arithmetic',data['absence_paths'],flush=True)

if __name__=='__main__': main()
