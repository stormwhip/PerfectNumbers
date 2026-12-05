"""Pack and cold-check the strict f18:g6:h46 witness forests."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import json
from subprocess import run
import sys

from SixFortySixReplay import HERE,replay
from SixFortySixSearch import read,store


def pack():
    sys.set_int_max_str_digits(0)
    want=set(); cases={}; nested={}; deeper={}
    for p in sorted(HERE.glob('SixFortySix*.json')):
        if p.stem.endswith(('Factors','Packet','Receipt','EcppCache')):continue
        trial=read(p); under=trial.get('under'); axis=trial['axis']
        inner=trial.get('inner')
        if under is None:
            assert axis==1223; dest=cases
        elif inner is None:
            n=nested.setdefault(str(under),{'pivot':axis,'cases':{}});assert n['pivot']==axis
            dest=n['cases']
        else:
            n=deeper.setdefault((str(under),str(inner)),{'pivot':axis,'cases':{}});assert n['pivot']==axis
            dest=n['cases']
        for k,rec in trial['cases'].items():
            if rec.get('strict') and k not in dest:dest[k]=rec['forest']
    for (k,h),v in deeper.items():
        nested[k]['cases'].setdefault(h,v)
    for k,v in nested.items():
        if k not in cases:cases[k]=v
    def scan(node):
        if 'pivot' in node:
            want.add(node['pivot'])
            for c in node['cases'].values():scan(c)
        else:
            want.update(node['roots']);want.update(p for p,_ in node['owners'])
    tree={'pivot':1223,'cases':dict(sorted(cases.items(),key=lambda x:int(x[0])))};scan(tree)
    want={p for p in want if p>=2**64}
    book={}
    for folder in sorted(HERE.parent.glob('Round*')):
        for fp in folder.glob('*Packet.json'):
            item=read(fp)
            if type(item.get('ecpp')) is dict:
                book.update({str(q):item['ecpp'][str(q)] for q in want if str(q) in item['ecpp']})
    cache=HERE/'SixFortySixEcppCache.json'
    if cache.exists():book.update(read(cache))
    missing=sorted(want-set(map(int,book)),reverse=True)
    print('packet cases',len(cases),'ECPP',len(want),'missing',len(missing),flush=True)
    def prove(batch):
        command=['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']
        cp=run(command,input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in batch),capture_output=True,text=True,check=True,timeout=240)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]
        assert [c[0][0] for c in chains]==batch,cp.stderr
        return {str(c[0][0]):c for c in chains}
    with ThreadPoolExecutor(max_workers=5) as ex:
        for job in as_completed([ex.submit(prove,missing[i:i+8]) for i in range(0,len(missing),8)]):
            book.update(job.result());store(cache,book)
            print('ECPP missing',len(want-set(map(int,book))),flush=True)
    path=HERE/'SixFortySixPacket.json'
    store(path,{'scope':[7,24,18,6,46],'proof':tree,'ecpp':{str(p):book[str(p)] for p in sorted(want)}})
    receipt=replay(path);store(HERE/'SixFortySixReceipt.json',receipt)
    print('remaining',receipt['remaining'],'sha256',receipt['sha256'],flush=True)


if __name__=='__main__':pack()
