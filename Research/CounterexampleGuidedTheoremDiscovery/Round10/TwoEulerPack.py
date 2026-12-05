"""Pack and independently replay strict f2:g1 forest hints on the fixed exact axis."""
from concurrent.futures import ThreadPoolExecutor
import json
from subprocess import run
import sys

from TwoEulerScreen import HERE,R9,R6,R3,Z,exact
from AssistTwo import GP,read,store,verify


def main():
    sys.set_int_max_str_digits(0)
    _,_,ds,tail=exact()
    inp=read(HERE/'TwoEulerScreen.json')
    assert inp['pivot']==Z and inp['domain']==list(map(int,ds)) and inp['tail']==tail
    cases={h:r['forest'] for h,r in inp['cases'].items() if r['strict_hint']}
    delta='--delta' in sys.argv[1:]
    nested=delta or '--nested' in sys.argv[1:]
    if nested:
        cases={}
        prior=read(HERE/'TwoEulerNestedPacket.json')['cases']['1']['cases'] if delta else {}
        for path in sorted(HERE.glob('TwoEulerNestedH*.json')):
            h=path.stem.removeprefix('TwoEulerNestedH')
            n=read(path)
            new={k:r['forest'] for k,r in n['cases'].items()
                 if r['strict_hint'] and k not in prior.get(h,{}).get('cases',{})}
            if new or h not in prior:
                cases[h]={'pivot':n['pivot'],'cases':new}
    def labels(n):
        if 'pivot' in n:
            yield n['pivot']
            for x in n['cases'].values():yield from labels(x)
        else:
            yield from n['roots']
            yield from (u for u,v in n['owners'])
    need={p for n in cases.values() for p in labels(n) if p>=2**64}
    book={}
    for folder in (R3,R3.parent/'Round4',R3.parent/'Round5',R6,R9):
        for fp in folder.glob('*.json'):
            obj=read(fp)
            if isinstance(obj,dict) and isinstance(obj.get('ecpp'),dict):
                book.update({k:v for k,v in obj['ecpp'].items() if int(k) in need})
    for name in ('TwoEulerPacket','TwoEulerNestedPacket'):
        base=HERE/(name+'.json')
        if base.exists():book.update({k:v for k,v in read(base)['ecpp'].items() if int(k) in need})
    todo=sorted(need-set(map(int,book)))
    print('ECPP',len(todo),'of',len(need),'leaves',len(cases),flush=True)
    def certify(group):
        cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in group),text=True,capture_output=True,check=True,timeout=240)
        got=[json.loads(l) for l in cp.stdout.splitlines() if l.startswith('[')]
        assert [c[0][0] for c in got]==group
        return {str(c[0][0]):c for c in got}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for b in pool.map(certify,[todo[i:i+9] for i in range(0,len(todo),9)]):book.update(b)
    stem='TwoEulerDelta' if delta else 'TwoEulerNested' if nested else 'TwoEuler'
    tmp=HERE/(stem+'Pending.json')
    store(tmp,{'key':[7,24],'first':2,'cases':{'1':{'pivot':Z,'cases':cases}},'ecpp':book})
    rec=verify(tmp)
    tmp.replace(HERE/(stem+'Packet.json'))
    store(HERE/(stem+'Receipt.json'),rec)
    print('remaining',rec['cases']['1']['remaining'],'sha256',rec['sha256'],flush=True)


if __name__=='__main__':
    main()
