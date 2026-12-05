"""Package direct or partial fifth-level strict leaves and cold replay LowTwo."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from subprocess import run
import sys

from EulerNarrow import HERE,R10,R9,R6,R3,CASES,read,store
from TwoEulerScreen import Z
from AssistTwo import GP,verify


def pack(tag,selection):
    out={}
    for h,k in sorted(selection):
        head=HERE/f'EulerNarrowH{h}K{k}'
        fd=head.with_name(head.name+'Direct.json'); fs=head.with_name(head.name+'Split.json')
        direct=read(fd) if fd.exists() else {}
        if direct.get('strict_hint'):
            node=direct['forest']
        elif fs.exists():
            r=read(fs)
            node={'pivot':r['pivot'],'cases':{j:v['forest'] for j,v in r['cases'].items() if v['strict_hint']}}
            six=HERE/'EulerNarrowSixth.json'
            if tag=='Sixth' and (h,k)==(2,16):
                sub=read(six)
                node['cases']={'18':{'pivot':sub['pivot'],'cases':{
                    j:v['forest'] for j,v in sub['cases'].items() if v['strict_hint']}}}
        else:continue
        pivot=read(R10/f'TwoEulerNestedH{h}.json')['pivot']
        out.setdefault(str(h),{'pivot':pivot,'cases':{}})['cases'][str(k)]=node
    if not out:raise SystemExit('no candidates')
    def gather(n):
        if 'pivot' in n:
            yield n['pivot']
            for x in n['cases'].values():yield from gather(x)
        else:
            yield from n['roots']
            yield from (p for p,q in n['owners'])
    tree={'pivot':Z,'cases':out}; need={q for q in gather(tree) if q>=2**64}
    book={}
    for folder in (R3,R3.parent/'Round4',R3.parent/'Round5',R6,R9,R10,HERE):
        for path in folder.glob('*Packet.json'):
            if path.stem.endswith('Pending'):continue
            obj=read(path)
            book.update({k:v for k,v in obj.get('ecpp',{}).items() if int(k) in need})
    todo=sorted(need-set(map(int,book)))
    print('ECPP',len(todo),'of',len(need),flush=True)
    def certify(group):
        s='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in group)
        cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input=s,text=True,capture_output=True,check=True,timeout=240)
        c=[json.loads(l) for l in cp.stdout.splitlines() if l.startswith('[')]
        assert [x[0][0] for x in c]==group
        return {str(x[0][0]):x for x in c}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(certify,[todo[i:i+9] for i in range(0,len(todo),9)]):book.update(r)
    stem='EulerNarrow'+tag; tmp=HERE/(stem+'Pending.json')
    store(tmp,{'key':[7,24],'first':2,'cases':{'1':tree},'ecpp':book})
    r=verify(tmp); tmp.replace(HERE/(stem+'Packet.json')); store(HERE/(stem+'Receipt.json'),r)
    print(r['sha256'],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('tag');p.add_argument('paths',nargs='*')
    a=p.parse_args(); assert a.tag.isalpha(); paths={tuple(map(int,x.split(':'))) for x in a.paths} if a.paths else CASES
    assert paths<=CASES; pack(a.tag,paths)
