"""Reconstruct exact compulsory residuals and rank new split axes (discovery only)."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import reduce
from math import gcd
from pathlib import Path
from subprocess import run,TimeoutExpired
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round3'))
from SevenSearch import C, Q, child_domain, read, store
from SevenEcm import ECM, LIB
from sympy import divisors,factorint,isprime

P=1459180622460730357595416187071631


def components(base,h):
    parts={1:base-1}
    for d in divisors(h+1)[1:]:
        parts[d]=reduce(lambda n,j:n//parts[j] if d%j==0 else n,parts,base**d-1)
        yield d,parts[d]


def peel(n,labels):
    for q in sorted(labels):
        while n%q==0: n//=q
    return n


def attempt(item,time):
    key,n,b1,curves,worker=item
    start=perf_counter()
    try:
        cp=run(['wsl','-d','Ubuntu','--','timeout',str(time),'env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c',str(curves),str(b1)],input=f'{n}\n',capture_output=True,text=True,timeout=time+3)
        vals={int(t) for t in cp.stdout.split() if t.isdecimal()}
        status=cp.returncode
    except TimeoutExpired:
        vals=set();status='host-timeout'
    # An ECM output may be composite. Retain only validated prime hints,
    # including an exact prime complement if one becomes available.
    accepted={q for q in vals if 2<q<n and n%q==0 and isprime(q)}
    return {'component':key,'bits':n.bit_length(),'B1':b1,'curves':curves,'worker':worker,
            'status':status,'seconds':round(perf_counter()-start,4),'labels':sorted(accepted)}


def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('second',type=int,choices=(6,10))
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--prior',type=Path)
    ap.add_argument('--seconds',type=float,default=50)
    ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--b1',type=int,default=160000)
    ap.add_argument('--curves',type=int,default=200)
    a=ap.parse_args()
    if a.out.parent.resolve()!=HERE or not a.out.name.startswith('AssistEighteenLow') or a.out.exists() or min(a.seconds,a.workers,a.b1,a.curves)<=0:
        ap.error('new AssistEighteenLow output name and positive bounded budget required')
    prefix=[(7,24),(Q,18)]; ds,tail=child_domain(prefix,(19,),P); rows=ds[str(a.second)]
    st=C.State(rows); book={}; labels=set(); work={}; meta={}
    # Explicitly enumerate cyclotomic pieces of the exact input; no forest,
    # donor file, or previously selected proof pivot seeds this search.
    for q,h in rows:
        for d,piece in components(q,h):
            r=gcd(st.D,piece)
            if r<=1: continue
            k=f'{q},{h},{d}'
            small={int(v) for v in factorint(r,limit=40000,use_ecm=False) if int(v)>2 and isprime(v)}
            if a.prior:
                old=read(a.prior)
                if old['rows']!=[list(pair) for pair in rows]:
                    raise ValueError('foreign prior scope')
                small.update(v for v in old['components'].get(k,{}).get('labels',[]) if st.D%v==0 and piece%v==0 and isprime(v))
            left=peel(r,small)
            if left>1 and isprime(left): small.add(left); left=1
            meta[k]={'original_bits':r.bit_length(),'residual_bits':left.bit_length() if left>1 else 0,'labels':sorted(small)}
            if left>1:work[k]=left
    tasks=[(k,n,a.b1,a.curves,i) for k,n in work.items() for i in range(a.workers)]
    records=[]
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        for m in pool.map(lambda item:attempt(item,a.seconds),tasks):
            records.append(m);print(m,flush=True)
    for k,n in work.items():
        live=set(meta[k]['labels'])|{q for r in records if r['component']==k for q in r['labels']}
        left=peel(n,live)
        if left>1 and isprime(left):live.add(left);left=1
        meta[k]['labels']=sorted(live);meta[k]['residual_bits']=left.bit_length() if left>1 else 0
    for k,v in meta.items():
        labels.update(v['labels']); owner_height=k.rsplit(',',1)[0]
        book[owner_height]=sorted(set(book.get(owner_height,()))|set(v['labels']))
    axes=[]
    for q in sorted(labels):
        assert q not in st.rows and q not in st.bad and st.D%q==0
        vs,t=child_domain(rows,(19,),q)
        axes.append({'pivot':q,'domain':list(map(int,vs)),'tail':t})
    axes.sort(key=lambda x:(len(x['domain']),-x['pivot']))
    store(a.out,{'rows':rows,'second_pivot':P,'second_domain':list(map(int,ds)),'second_tail':tail,'components':meta,
                 'attempts':records,'factors':book,'axes':axes})
    print('narrowest',[(r['pivot'],len(r['domain']),r['tail']) for r in axes[:6]],flush=True)


if __name__=='__main__':main()
