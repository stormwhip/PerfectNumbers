"""Pack strict assisted f18 leaves into an ordinary cold-authenticated packet."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from subprocess import run
import sys

from AssistEighteenSearch import HERE,ROOT,P,C,Trial,child_domain,read,store,rows_at
from AutoAbsence import B,verify


def compact(rows,rec):
    f=rec['forest']; rt,ed,h=(f[k] for k in ('roots','owners','head'))
    s=C.State(rows,absent=rec['absent'])
    def trim(roots,edges):
        live=set(roots); out=[]
        for q,z in edges:
            if z in live: out.append([q,z]); live.add(q)
        return out
    def val(roots,edges): return C.Forest(s,roots,edges,h).lower()[0]
    assert val(rt,ed)>B
    for span in (384,192,96):
        i=0
        while i<len(ed):
            shorter=trim(rt,ed[:i]+ed[i+span:])
            if val(rt,shorter)>B: ed=shorter
            else: i+=span
    return {'roots':rt,'owners':ed,'head':h}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('tags',nargs='+');p.add_argument('--out',required=True);p.add_argument('--only',nargs='+'); a=p.parse_args()
    assert a.out.isalnum() and all(t.isalnum() for t in a.tags)
    seeds={}
    for t in a.tags: seeds.update(read(HERE/f'AssistEighteen{t}.json'))
    ds,_=child_domain(ROOT,(19,),P); out={}; want={P}
    for g,rows in ds.items():
        rec=seeds.get(g,{})
        if not rec.get('strict') or (a.only and g not in a.only): continue
        assert rows==rows_at(g)
        f=compact(rows,rec); want.update(q for q in f['roots']+[q for q,z in f['owners']] if q>=2**64)
        out[g]={'absent':rec['absent'],'forest':f} if rec['absent'] else f
        print('compacted',g,len(f['owners']),flush=True)
    assert out
    cfg=argparse.Namespace(donors=False,no_bank=True,resume=False,tag='AssistEighteenPack',factor_source=[])
    t=Trial(cfg); cache=HERE/f'AssistEighteen{a.out}EcppCache.json'; book=read(cache) if cache.exists() else {}
    compulsory=read(HERE.parent/'Round4/CompulsoryF18.json')['ecpp']; book.update({str(q):compulsory[str(q)] for q in want if str(q) in compulsory})
    book.update({str(q):t.book[q] for q in want if t.certified(q)})
    missing=sorted(want-set(map(int,book)))
    print('ECPP',len(want),'missing',len(missing),flush=True)
    def prove(batch):
        cmd=['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']
        cp=run(cmd,input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),text=True,capture_output=True,timeout=300,check=True)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]; assert [c[0][0] for c in chains]==batch,cp.stderr
        return {str(c[0][0]):c for c in chains}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(prove,reversed([missing[i:i+8] for i in range(0,len(missing),8)])):
            book.update(result);store(cache,book)
    dest=HERE/f'AssistEighteen{a.out}Packet.json'; store(dest,{'key':[7,24],'first':18,'proof':{'pivot':P,'cases':out},'ecpp':{str(q):book[str(q)] for q in sorted(want)}})
    receipt=verify(dest);store(HERE/f'AssistEighteen{a.out}Receipt.json',receipt)
    print('cold paths',receipt['strict_leaf_paths'],'open',receipt['open_paths'],flush=True)

if __name__=='__main__': main()
