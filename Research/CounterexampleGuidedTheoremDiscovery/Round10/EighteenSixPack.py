"""Pack strict g6 forests with exact used ECPP subjects, then cold replay the union."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from subprocess import run
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round7'))
from AutoAbsence import child_domain,C,B,require
from EighteenSixReturn import P,Q,Z


def load(p): return json.loads(p.read_bytes())
def dump(p,x): p.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='ascii')


def certify(batch):
    cmd=['wsl','-d','Ubuntu','--','/home/storm/opt/p19-tools/usr/bin/gp','-fq','-s','128M']
    cp=run(cmd,input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),text=True,capture_output=True,timeout=150,check=True)
    out=[json.loads(x) for x in cp.stdout.splitlines() if x.startswith('[')]
    assert [c[0][0] for c in out]==batch,cp.stderr
    return {str(c[0][0]):c for c in out}


def main():
    sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stages',nargs='+');parser.add_argument('--tag',required=True);a=parser.parse_args()
    assert a.tag.isalnum() and all(x.isalnum() for x in a.stages)
    known={}
    for tag in a.stages:
        for h,rec in load(HERE/f'EighteenSixScreen{tag}.json').items():
            if rec.get('strict'):known[h]=rec
    arithmetic=load(HERE/'EighteenSixReturnReceipt.json'); prior=child_domain([(7,24),(Q,18)],(19,),P)[0]['6']
    ds,_=child_domain(prior,(19,),Z); tree={}; want={P}
    # Initial fourth screens predate explicit pivot metadata; recover it from
    # the exact fourth row and recheck the compatible domain.
    for key,rec in sorted(known.items(),key=lambda item:('/' in item[0],item[0])):
        path=key.split('/');h=path[0]
        rows=ds[h];assert h in arithmetic['open']
        if 'empty_split' in rec:
            q=rec['empty_split']; assert not child_domain(rows,(19,),q)[0]
            tree[h]={'pivot':q,'cases':{}}
            if q>=2**64:want.add(q)
            continue
        if len(path)==2:
            k=path[1];q=rec.get('fourth_pivot') or rec['rows'][-1][0]
            if h in tree and 'pivot' not in tree[h]:continue
            sub,_=child_domain(rows,(19,),q);rows=sub[k]
            inner=tree.setdefault(h,{'pivot':q,'cases':{}});assert inner['pivot']==q
            if q>=2**64:want.add(q)
        assert [list(r) for r in rows]==rec['rows']
        f=rec['forest'];state=C.State(rows,absent=tuple(rec['absent']))
        assert C.Forest(state,f['roots'],f['owners'],f['head']).lower()[0]>B
        leaf={'forest':f,'absent':rec['absent']} if rec['absent'] else f
        if len(path)==2:inner['cases'][k]=leaf
        else:tree[h]=leaf
        want.update(q for q in f['roots']+[p for p,z in f['owners']] if q>=2**64)
    assert tree
    books={}
    for r in range(3,10):
        for fp in (HERE.parent/f'Round{r}').glob('*.json'):
            if 'Packet' not in fp.name and not fp.name.startswith(('SevenF','CompulsoryF','NearSevenF','F36Upper','AssistThirtySix')):continue
            try: x=load(fp)
            except json.JSONDecodeError: continue
            if isinstance(x,dict) and 'ecpp' in x:books.update({k:v for k,v in x['ecpp'].items() if int(k) in want})
    cache=HERE/'EighteenSixEcppCache.json'
    if cache.exists():books.update({k:v for k,v in load(cache).items() if int(k) in want})
    remaining=sorted(want-set(map(int,books)))
    print('forests',len(tree),'ECPP wanted',len(want),'new',len(remaining),flush=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        for book in pool.map(certify,[remaining[k:k+12] for k in range(0,len(remaining),12)]):books.update(book);dump(cache,books)
    dest=HERE/f'EighteenSix{a.tag}Packet.json'; assert not dest.exists()
    dump(dest,{'key':[7,24],'first':18,'proof':{'pivot':P,'cases':{'6':{'pivot':Z,'cases':tree}}},'ecpp':books})
    cp=run([sys.executable,'-I','-S','-B',str(HERE/'EighteenSixReplay.py'),str(dest)],text=True,capture_output=True,timeout=400)
    if cp.returncode: raise RuntimeError(cp.stderr)
    report=json.loads(cp.stdout); dump(HERE/f'EighteenSix{a.tag}Receipt.json',report)
    print('cold joined open at g6',report['proof']['cases']['6']['missing'],flush=True)


if __name__=='__main__':main()
