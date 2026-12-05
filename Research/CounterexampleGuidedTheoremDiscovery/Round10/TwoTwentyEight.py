"""Bounded assisted f2:g28 discovery and isolated low-two packet production."""
import argparse,json,sys
from pathlib import Path
from subprocess import run
from time import perf_counter

HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path.insert(0,str(R/'Round6'))
from LowTwo import B,C,P,FIRST,BASE,derive,child_domain,verify
from LowTwoSearch import grow,score,compact,Trial,read,store,GP


def scope(pivot):
    rows=child_domain(FIRST,BASE,P)[0]['28']
    ban,local=derive(rows); assert not local['reason']
    st=C.State(rows,absent=ban[1:]); assert st.D%pivot==0
    ds,tail=child_domain(rows,ban,pivot)
    return rows,ban,ds,tail


def discovery(a):
    rows,ban,ds,tail=scope(a.pivot)
    cfg=argparse.Namespace(**read(R/'Round3'/'SevenTrialF2.json')['config'])
    cfg.donors=a.donors; cfg.factor_source=[p for i in (3,4,5,6,9) for p in sorted((R/f'Round{i}').glob('*Factors.json'))]
    cfg.resume=False;cfg.preserve=True;cfg.head=96;cfg.limit=a.limit;cfg.bits=a.bits;cfg.rounds=100;cfg.witnesses=450
    cfg.edges=a.edges
    tr=Trial(cfg)
    for i in (6,9):
        for p in sorted((R/f'Round{i}').glob('*Packet.json')):
            if p.stat().st_size<1500000: tr.visit(read(p))
    tr.labels.update(tr.book);tr.ordered=sorted(tr.labels)
    old=read(R/'Round9'/'AssistTwoDeep28Direct.json')['forest']
    path=HERE/f'TwoTwentyEight{a.tag}.json'
    out=read(path) if path.exists() else {'pivot':a.pivot,'domain':list(map(int,ds)),'tail':tail,'cases':{}}
    assert (out['pivot'],out['domain'],out['tail'])==(a.pivot,list(map(int,ds)),tail)
    for h in a.only:
        k=str(h)
        if h and k not in ds:
            print(h,'outside exact domain',flush=True); continue
        rr=ds[k] if h else rows
        b,l=derive(rr,ban)
        if l['reason']: print(h,l,flush=True); continue
        previous=out['cases'].get(k,{})
        if previous.get('strict_hint'):continue
        v=grow(tr,rr,b,previous.get('forest',old),a.seconds)
        if v['floor']>=previous.get('floor',0):out['cases'][k]=v
        store(path,out)
        print(h, v['floor'],v['strict_hint'],v['seconds'],len(v['forest']['roots']),len(v['forest']['owners']),flush=True)


def pack(a):
    prev=read(HERE/f'TwoTwentyEight{a.tag}.json');pivot=prev['pivot']
    rows,ban,ds,tail=scope(pivot);assert list(map(int,ds))==prev['domain'] and tail==prev['tail']
    want=set();cases={}
    for h,v in prev['cases'].items():
        if not v['strict_hint'] or (a.only and int(h) not in a.only):continue
        rr=ds[h] if h!='0' else rows
        b,l=derive(rr,ban); assert not l['reason']
        forest=v['forest']; simple={**forest,'owners':[]}
        if score(C.State(rr,absent=b[1:]),simple)[0]>B:
            forest=simple
        f=compact(rr,b,forest,96);want.update(q for q in f['roots']+[p for p,z in f['owners']] if q>=2**64);cases[h]=f
        print('compacted',h,len(f['roots']),len(f['owners']),flush=True)
    assert cases
    if '0' in cases:
        node=cases['0']; assert len(cases)==1
    else:
        node={'pivot':pivot,'cases':cases}
        if pivot>=2**64:want.add(pivot)
    have={}
    for directory in ('Round2','Round3','Round4','Round5','Round6','Round9'):
        for p in (R/directory).glob('*.json'):
            if 'Packet' in p.stem or 'Certificate' in p.stem or p.stem.startswith('Batch7ScalingF'):
                have.update({k:v for k,v in read(p).get('ecpp',{}).items() if int(k) in want})
    miss=sorted(want-set(map(int,have)))
    print('want/missing',len(want),len(miss),flush=True)
    for i in range(0,len(miss),16):
        chunk=miss[i:i+16];cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in chunk),text=True,capture_output=True,check=True,timeout=120)
        chains=[json.loads(x) for x in cp.stdout.splitlines() if x.startswith('[')];assert [c[0][0] for c in chains]==chunk;have.update({str(c[0][0]):c for c in chains})
    stem='TwoTwentyEight' if a.tag=='Tail' else f'TwoTwentyEight{a.tag}'
    if a.packet_tag:stem=f'TwoTwentyEight{a.packet_tag}'
    dest=HERE/f'{stem}Pending.json';store(dest,{'key':[7,24],'first':2,'cases':{'28':node},'ecpp':have})
    got=verify(dest); dest.replace(HERE/f'{stem}Packet.json');store(HERE/f'{stem}Receipt.json',got)
    print('f2:g28 result',got['cases']['28'],flush=True)


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('probe','pack'));p.add_argument('--only',nargs='+',type=int);p.add_argument('--pivot',type=int,default=2551);p.add_argument('--tag',default='Tail');p.add_argument('--seconds',type=float,default=9);p.add_argument('--limit',type=int,default=6000);p.add_argument('--bits',type=int,default=2300);p.add_argument('--edges',type=int,default=1600);p.add_argument('--donors',action='store_true')
    p.add_argument('--packet-tag')
    a=p.parse_args(); assert a.tag.isalnum() and (not a.packet_tag or a.packet_tag.isalnum()); t=perf_counter()
    if a.mode=='probe':assert a.only;discovery(a)
    else:pack(a)
    print('wall',round(perf_counter()-t,3),flush=True)


if __name__=='__main__':main()
