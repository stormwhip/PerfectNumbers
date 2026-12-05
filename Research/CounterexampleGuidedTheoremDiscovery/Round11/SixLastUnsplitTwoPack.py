"""Pack h2 fourth forests only, with independently authenticated arithmetic leaves."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from subprocess import run
import sys
from SixLastUnsplitSearch import HERE,R10,Z2,scope,child_domain,C,read,store,Trial
from SixLastUnsplitReplay import replay
from SixUnsplitSearch import P,Z
from AutoAbsence import B


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('tags',nargs='+');p.add_argument('--out',required=True);p.add_argument('--base');a=p.parse_args()
    assert a.out.isalnum() and all(t.isalnum() for t in a.tags) and (a.base is None or a.base.isalnum())
    d={}
    for t in a.tags:d.update(read(HERE/f'SixLastUnsplit{t}.json'))
    children,_=child_domain(scope(2),(19,),Z2);prior={};want={P}; leaves={}
    if a.base:
        prior=read(HERE/f'SixLastUnsplit{a.base}Packet.json'); leaves.update(prior['proof']['cases']['6']['cases']['2']['cases']); want.update(map(int,prior['ecpp']))
    for k,rows in children.items():
        if k in leaves:continue
        rec=d.get(k,{})
        if not rec.get('strict'):continue
        assert [list(r) for r in rows]==rec['rows']
        f=rec['forest'];rt,ed,h=(f[x] for x in ('roots','owners','head'));s=C.State(rows,absent=rec['absent']); l,u=-1,len(ed)
        def strict(edges):return C.Forest(s,rt,edges,h).lower()[0]>B
        assert strict(ed)
        while u-l>128:
            m=(l+u)//2
            if strict(ed[:m]):u=m
            else:l=m
        f={**f,'owners':ed[:u]}
        want.update(q for q in rt+[q for q,z in f['owners']] if q>=2**64)
        leaves[k]={'absent':rec['absent'],'forest':f} if rec['absent'] else f
        print('compacted',k,len(f['owners']),flush=True)
    cache=HERE/'SixLastUnsplitTwoEcpp.json';book=read(cache) if cache.exists() else {};book.update(prior.get('ecpp',{}))
    raw=read(R10/'EighteenSixBoundedPacket.json')['ecpp'];book.update({str(q):raw[str(q)] for q in want if str(q) in raw})
    cfg=argparse.Namespace(donors=False,no_bank=True,resume=False,tag='SixLastUnsplitTwoPack',factor_source=[]);t=Trial(cfg)
    book.update({str(q):t.book[q] for q in want if t.certified(q)});missing=sorted(want-set(map(int,book)))
    print('forests',len(leaves),'ecpp',len(want),'missing',len(missing),flush=True)
    def prove(batch):
        cmd=['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']
        c=run(cmd,input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),text=True,capture_output=True,timeout=250,check=True)
        out=[json.loads(s) for s in c.stdout.splitlines() if s.startswith('[')];assert [x[0][0] for x in out]==batch,c.stderr
        return {str(x[0][0]):x for x in out}
    with ThreadPoolExecutor(max_workers=4) as e:
        for r in e.map(prove,reversed([missing[i:i+8] for i in range(0,len(missing),8)])):
            book.update(r);store(cache,book)
    stem=f'SixLastUnsplit{a.out}';dest=HERE/f'{stem}Packet.json'
    store(dest,{'key':[7,24],'first':18,'proof':{'pivot':P,'cases':{'6':{'pivot':Z,'cases':{'2':{'pivot':Z2,'cases':leaves}}}}},'ecpp':{str(q):book[str(q)] for q in sorted(want)}})
    result=replay(dest);store(HERE/f'{stem}Receipt.json',result);print('h2 complete',result['h2_complete'],'missing',result['proof']['cases']['6']['cases']['2']['missing'],flush=True)

if __name__=='__main__':main()
