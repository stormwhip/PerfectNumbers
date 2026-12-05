"""Discovery-only packing of strict g10 forests with independently checked ECPP."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
import json
from subprocess import run
import sys

from EighteenTenReplay import HERE,PIVOT,C,BAD,old_scope,child_domain,replay
from AssistEighteenPack import compact
from AssistEighteenSearch import Trial, read, store


def main():
    sys.set_int_max_str_digits(0)
    seeds={}
    for tag in ('Low','Middle','High'):
        seeds.update(read(HERE/f'EighteenTen{tag}.json'))
    live,_=child_domain(old_scope()['scope'],BAD,PIVOT)
    assert seeds.keys()==live.keys()-{'40'}
    forest={}
    for h,item in seeds.items():
        assert item['strict']
        forest[h]=compact(live[h],{**item,'absent':(3,)})
    want={p for f in forest.values() for p in f['roots']+[q for q,z in f['owners']] if p>=2**64}
    cfg=argparse.Namespace(donors=False,no_bank=True,resume=False,tag='EighteenTenPack',factor_source=[])
    t=Trial(cfg)
    for path in (HERE.parent/'Round9').glob('AssistEighteen*Packet.json'):
        t.visit(read(path))
    cache=HERE/'EighteenTenEcppCache.json'
    book=read(cache) if cache.exists() else {}
    book.update({str(p):t.book[p] for p in want if t.certified(p)})
    missing=sorted(want-set(map(int,book)),reverse=True)
    print('ECPP subjects',len(want),'missing',len(missing),flush=True)
    def prove(batch):
        cmd=['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']
        cp=run(cmd,input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in batch),text=True,capture_output=True,timeout=230,check=True)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]
        assert [c[0][0] for c in chains]==batch,cp.stderr
        return {str(c[0][0]):c for c in chains}
    with ThreadPoolExecutor(max_workers=6) as pool:
        jobs=[pool.submit(prove,missing[i:i+6]) for i in range(0,len(missing),6)]
        for job in as_completed(jobs):
            book.update(job.result());store(cache,book)
            print('ECPP remaining',len(want-set(map(int,book))),flush=True)
    dest=HERE/'EighteenTenPacket.json'
    pkt={'key':[7,24],'first':18,'second':10,'pivot':PIVOT,
         'forests':dict(sorted(forest.items(),key=lambda kv:int(kv[0]))),
         'ecpp':{str(p):book[str(p)] for p in sorted(want)}}
    store(dest,pkt)
    out=replay(dest);store(HERE/'EighteenTenReceipt.json',out)
    print(json.dumps(out),flush=True)


if __name__=='__main__':
    main()
