"""Produce the portable LowFour packet; not needed by cold replay."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from subprocess import run
import sys
from time import perf_counter

from LowFourSearch import B,BAD,C,HERE,P,ROOT,R3,Trial,child_domain,read,store


def compact(rows,f):
    state=C.State(rows,absent=(3,))
    rt,ed,h=(f[k] for k in ('roots','owners','head'))
    def trim(roots,edges):
        live=set(roots); out=[]
        for q,z in edges:
            if z in live: out.append([q,z]); live.add(q)
        return out
    def val(roots,edges): return C.Forest(state,roots,edges,h).lower()[0]
    assert val(rt,ed)>B
    # The near-bound leaves preserve reasonable margin without exhaustive minimization.
    for span in (256,128,64):
        i=0
        while i<len(ed):
            shorter=trim(rt,ed[:i]+ed[i+span:])
            if val(rt,shorter)>B:
                ed=shorter
            else:
                i+=span
    v=val(rt,ed); assert v>B
    return {'roots':rt,'owners':ed,'head':h},len(str(v))-1


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--jobs',type=int,default=4);p.add_argument('--uncompacted',action='store_true'); a=p.parse_args()
    start=perf_counter(); prior={**read(HERE/'LowFourHard.json'),**read(HERE/'LowFourHigh.json')}; ds,_=child_domain(ROOT,BAD,P)
    assert ds.keys()==prior.keys()
    out={}; want={P}
    for g,rows in ds.items():
        rec=prior[g]['direct']; assert rec['strict']
        f,floor=(rec['forest'],rec['floor']) if a.uncompacted else compact(rows,rec['forest'])
        out[g]=f;want.update(q for q in f['roots']+[q for q,z in f['owners']] if q>=2**64)
        print(g,floor,len(f['owners']),flush=True)
    cfg=argparse.Namespace(donors=False,no_bank=True,resume=False,tag='LowFourPack',factor_source=[])
    t=Trial(cfg); cache=HERE/'LowFourEcppCache.json'; book=read(cache) if cache.exists() else {}
    book.update({str(q):t.book[q] for q in want if t.certified(q)})
    missing=sorted(want-set(map(int,book)))
    print('ECPP subjects',len(want),'missing',len(missing),'elapsed',round(perf_counter()-start,2),flush=True)
    gp='/home/storm/opt/p19-tools/usr/bin/gp'
    def prove(batch):
        cmd=['wsl','-d','Ubuntu','--',gp,'-fq','-s','128M']
        text='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch)
        cp=run(cmd,input=text,text=True,capture_output=True,timeout=180,check=True)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]
        assert [c[0][0] for c in chains]==batch,cp.stderr
        return {str(c[0][0]):c for c in chains}
    batches=[missing[i:i+8] for i in range(0,len(missing),8)]
    # Larger subjects first leave room to overlap slower chains with others.
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for result in pool.map(prove,reversed(batches)):
            book.update(result);store(cache,book)
            print('ECPP',sum(str(q) in book for q in want),'elapsed',round(perf_counter()-start,2),flush=True)
    dest=HERE/'LowFourPacket.json'; store(dest,{'key':[7,24],'first':4,'pivot':P,'cases':out,'ecpp':{str(q):book[str(q)] for q in sorted(want)}})
    print(dest.name,'built',round(perf_counter()-start,2),flush=True)

if __name__=='__main__': main()
