"""Offline (19,30) V22 residual-cell checking; no hints trusted."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
import runpy
import subprocess
from math import gcd
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R=HERE.parents[1]
sys.path[:0]=[str(R/'ProofTreeV22'),str(R/'Night2400')]
import Verify
from BigPrime import load_registry, _decimal_json_subjects
from VerifyFibers import C,live,verify
P,E=19,30
T=243270318891483838103593381595151809701
SECOND={1:48837672001,2:1517447385988826624856071573502814124388188817307601190223067900871037679977,12:130027,18:42409}
B=10**2400
PINS={
    'FlashOvernight2400/Keys1930/Coverage.json':'42531f3a4d480c991b372acd0701dc2b120c61a758377562738b837a97cf2616',
    'Dec02Frontier2400/NineteenDomains/Certificates.json':'29f0d4a68277cd94e158209fdcc6ac1b1a8f4dfaf64aeb1c7858cf8c5b9bc53b',
    'Dec02Frontier2400/NineteenDomains/GrowthCertsV2.json':'1ee0b88609023a6f41b33942025fa12b1ded6b1cc8d27226bbb256f97ce08965',
    'DualKeyBreakthrough2400/E/Domain.json':'cb23840f1bd17383e6372d91b15267cfeedecb8b8cbecaa08abf5f95e421dafb',
}


def pinned(path):
    raw=(R/path).read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==PINS[path]
    return json.loads(raw)


def kids(rows,q):
    st=C.State(rows)
    c=C.valuation(st.D,q)
    assert c
    f=c
    out=[]
    while st.base//q**c*q**f<=B:
        allrows=[*rows,(q,f)]
        a=1; x=1
        for z,e in allrows:
            a*= (z**(e+1)-1)//(z-1)
            x*=z**e
        valid_euler=[(z,e) for z,e in allrows if e%2]
        ok=len(valid_euler)<=1 and all(z%4==e%4==1 for z,e in valid_euler)
        odd=a//(1+len(valid_euler))
        independent=ok and a<=2*x and x*(odd//gcd(odd,x))<=B and all(odd%z**(e+1) for z,e in allrows)
        stock=st.possible(q,f,c) and live(C.State(allrows))
        assert independent==stock, (rows,q,f)
        if stock: out.append(f)
        f+=1
    return out,f


def cases(reg):
    assert C.sigma(P,E)==T and reg(T)
    first,tail=kids([(P,E)],T)
    assert len(first)==23 and tail==62 and set(SECOND)<=set(first)
    second={f:kids([(P,E),(T,f)],q) for f,q in SECOND.items()}
    assert all(reg(q) for q in SECOND.values())
    assert [len(d) for d,t in second.values()]==[53,11,70,80]
    assert [t for d,t in second.values()]==[215,31,283,213]
    domain={(f,h) for f,(hs,_) in second.items() for h in hs}
    hist=pinned('FlashOvernight2400/Keys1930/Coverage.json')
    parse=lambda ks:{tuple(map(int,s.split('_'))) for s in ks}
    rem=parse(hist['open'])
    assert len(rem)==177 and domain-rem==parse(hist['closed']) and rem<=domain
    for file,count in [('Certificates.json',154),('GrowthCertsV2.json',142)]:
        history=pinned('Dec02Frontier2400/NineteenDomains/'+file)['30']
        hclosed=parse(history['cells']); assert hclosed<=rem
        rem-=hclosed
        assert len(rem)==count and rem==parse(history['remaining'])
    assert Counter(f for f,h in rem)=={1:38,2:8,12:46,18:50}
    return first,tail,second,rem


def seed(f,h=None):
    base=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} {f}\n'
    return base if h is None else base+f'exact {SECOND[f]} {h}\n'


def prepare_registry():
    d=pinned('DualKeyBreakthrough2400/E/Domain.json')
    row={str(T):d['pivot_ecpp'],str(SECOND[2]):d['fibers']['2']['second_pivot_ecpp']}
    p=HERE/'Registry.json'
    if not p.exists(): p.write_text(json.dumps({'schema':'V22ECPP1','ecpp':_decimal_json_subjects(row)},indent=2)+'\n',encoding='ascii')


def main():
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prepare',action='store_true')
    cli.add_argument('--verify-historical-firsts',action='store_true')
    args=cli.parse_args()
    if args.prepare: prepare_registry()
    reg=load_registry(HERE/'Registry.json')
    first,tail,second,rem=cases(reg)
    if args.prepare:
        w=HERE/'Work'
        (w/'large.txt').write_text(f'{T}\n{SECOND[2]}\n', encoding='ascii')
        for f in SECOND: (w/f'F{f}.seed').write_text(seed(f),encoding='ascii')
        for f,h in rem: (w/f'F{f}_{h}.seed').write_text(seed(f,h),encoding='ascii')
        return
    frozen=R/'Night2400/Fibers19x30.json.gz'
    assert sha256(frozen.read_bytes()).hexdigest()=='da990213ce827464d480a9d37423195d5197375e0f385433bb571b92f6395c04'
    if args.verify_historical_firsts:
        historical=verify(frozen)
        assert historical['domain']==first and historical['open']==list(SECOND)
    else:
        historical=json.loads(gzip.decompress(frozen.read_bytes()))
        assert sorted(set(first)-set(map(int,historical['cases'])))==list(SECOND)
    whole=set()
    new=set()
    for p in sorted((HERE/'Certificates').glob('*.v22')):
        f,*hs=map(int,p.stem[1:].split('_')); assert f in SECOND and len(hs)<=1
        h=hs[0] if hs else None
        if h is None: whole.add(f)
        else:
            assert (f,h) in rem and (f,h) not in new
            new.add((f,h))
        r=Verify.verify_summary(seed(f,h),p.read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert r.proved
        print(json.dumps({'f':f,'h':h,'closed_leaves':r.closed_leaves,'operators':r.operators}),flush=True)
    assert not whole and len(new)==22
    assert Counter(f for f,h in new)=={1:5,2:1,12:7,18:9}
    eight=runpy.run_path(str(HERE/'F2H8'/'Satellite'/'CheckComplete.py'))['verify']()
    twelve=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                                    str(HERE/'F2H12'/'CheckComplete.py')], text=True))
    assert twelve['kind']=='EXACT_SECOND'
    for h,s in ((8,eight),(12,twelve)):
        cell=(s['f'],s['h'])
        assert s['status']=='PROVED' and s['open']==0 and s['key']==[P,E] and cell==(2,h) and cell in rem-new
        new.add(cell)
        print(json.dumps(s),flush=True)
    left=rem-new
    assert len(new)==24 and len(left)==118 and Counter(f for f,h in left)=={1:33,2:5,12:39,18:41}
    assert {h for f,h in left if f==2}=={1,2,4,6,10}
    print(json.dumps({'key':[P,E],'first_domain':first,'first_tail':tail,
                      'historical_first_open':list(SECOND),'new_whole_firsts':sorted(set(SECOND)-{f for f,h in left}),
                      'historical_second_count':len(rem),'new_direct_cells':sorted(new),
                      'open_seconds':{f:sorted(h for g,h in left if g==f) for f in SECOND},'remaining':len(left)}),flush=True)


if __name__=='__main__': main()
