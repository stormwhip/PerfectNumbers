"""Pack and cold-check strict h28 forest leaves and any strict sub-splits."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import json
from subprocess import run
import sys

from EighteenTwentyEightReplay import HERE,verify,anchor,child_domain,BASE,split_proof
from EighteenTwentyEightSearch import Trial,config,read,store


def pack():
    sys.set_int_max_str_digits(0)
    t=Trial(config()); want=set(); cases={}; nested={}
    arithmetic=set(map(str,split_proof(2551)['excluded']))
    for basename in ('Low','High','Weak','ModThree'):
        p=HERE/f'EighteenTwentyEight{basename}.json'
        if not p.exists(): continue
        trial=read(p); assert trial['pivot']==2551
        for h,r in trial['cases'].items():
            if h not in arithmetic and h not in cases and (r.get('strict_hint') or r.get('arithmetic')):
                cases[h]=r.get('forest',{})
    for p in sorted(HERE.glob('EighteenTwentyEightDeep*.json')):
        if p.stem.endswith('Hints'): continue
        trial=read(p); q=trial['pivot']
        if '2' in cases:break
        assert q==2801
        for h,r in trial['cases'].items():
            if r.get('strict_hint') or r.get('arithmetic'):nested[h]=r.get('forest',{})
    if nested:cases['2']={'pivot':2801,'cases':nested}
    def scan(node):
        if 'pivot' in node:
            want.add(node['pivot'])
            for c in node['cases'].values():scan(c)
        elif node:
            want.update(node['roots']);want.update(p for p,_ in node['owners'])
    for item in cases.values():scan(item)
    want={p for p in want if p>=2**64}
    book={}
    for folder in sorted(HERE.parent.glob('Round*')):
        if folder==HERE:continue
        for fp in folder.glob('*Packet.json'):
            item=read(fp)
            if type(item.get('ecpp')) is dict:
                book.update({str(q):item['ecpp'][str(q)] for q in want if str(q) in item['ecpp']})
    book.update({str(p):t.book[p] for p in want if t.certified(p)})
    cache=HERE/'EighteenTwentyEightEcppCache.json'
    if cache.exists():book.update(read(cache))
    missing=sorted(want-set(map(int,book)),reverse=True)
    print('packet cases',len(cases),'ECPP',len(want),'missing',len(missing),flush=True)
    def prove(batch):
        command=['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']
        cp=run(command,input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in batch),capture_output=True,text=True,check=True,timeout=220)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]
        assert [c[0][0] for c in chains]==batch,cp.stderr
        return {str(c[0][0]):c for c in chains}
    with ThreadPoolExecutor(max_workers=5) as ex:
        for job in as_completed([ex.submit(prove,missing[i:i+8]) for i in range(0,len(missing),8)]):
            book.update(job.result());store(cache,book)
            print('ECPP missing',len(want-set(map(int,book))),flush=True)
    path=HERE/'EighteenTwentyEightPacket.json'
    store(path,{'scope':[7,24,2,18,28],'pivot':2551,'cases':dict(sorted(cases.items(),key=lambda x:int(x[0]))),
                'ecpp':{str(p):book[str(p)] for p in sorted(want)}})
    receipt=verify(path); store(HERE/'EighteenTwentyEightReceipt.json',receipt)
    print('remaining',receipt['remaining'],'sha256',receipt['sha256'],flush=True)


if __name__=='__main__':pack()
