"""Verify compressed positive forests in the (19,276) cover; missing records leave OPEN.
Use --full only when every leaf from the exact complete split tree has been discharged.
A structural enumeration of histories does not prove the legacy siblings; invoke Full276.py.
"""
from pathlib import Path
from functools import cache
import sys,json,gzip,argparse
H=Path(__file__).resolve().parent;AST=H.parents[1]/'AstraFinalAfternoon2400';sys.path.insert(0,str(H));from StateReplay import T,Q,U,Recheck,C,child_domain,exact_absence_bound,B
from Abundancy import minimum
P0=((19,276),);V=400067671;W=235797225653123861
PA=P0+((T,2),);PB=P0+((T,28),);Z={2:4103952353318767,10:96363678060618912767001460162097737562998357547734903799,18:11545852353542399977872676567202255114767865123168521082403450097134053630410295027730443479954447842861913004223659060347753186604657,30:55572872471989}
SPLITS={PA:V,PB:U,P0+((T,16),):Q,PB+((U,10),):W}|{PA+((V,k),):z for k,z in Z.items()}

def check(data,full=False,where=None):
    assert __debug__ and data['key']==[19,276];book=Recheck(data['ecpp'],{});prime=cache(book.prime);trees={tuple(map(tuple,d['rows'])):d for d in data['trees']};assert len(trees)==len(data['trees']);read=set();missing=[];inherited=[];floors=[]
    def walk(rows):
        if rows in trees:
            read.add(rows);d=trees[rows];r=d['roots'];s=C.State(rows);assert not s.conflict and len(set(r))==len(r) and all(s.D%q==0 and prime(q) for q in r);assert all(prime(q) for q,h in rows)
            if where is not None and rows[1][1]!=where:return
            if d.get('abundant'):
                assert minimum(rows,r)>2;return
            e=list(map(tuple,d['owners']));head=d['head'];bad=d.get('bad',[]);assert len(set(bad))==len(bad) and all(prime(a) and a not in dict(rows) and a not in r and minimum(rows,r,a)>2 for a in bad)
            st=C.State(rows,absent=bad)
            if st.conflict:
                # The support lower bound proved this prime absent, yet an actual
                # fixed row forces it. This is a direct integer contradiction,
                # not acceptance of a tree just because State.conflict is set.
                assert not s.conflict and any(s.S%q==0 or q in dict(rows) for q in bad)
                return
            C.validate_forest(st,r,e,head,prime);a=C.Forest(st,r,e,head).lower()[0];b=exact_absence_bound(rows,r,e,head,st.bad,B);assert min(a,b)>B;assert len(str(min(a,b)))-1==d['floor'];floors.append(d['floor']);return
        choices={p[len(rows)][0] for p in trees if len(p)>len(rows) and p[:len(rows)]==rows}
        if rows in SPLITS:z=SPLITS[rows];assert not choices or choices=={z}
        elif choices:assert len(choices)==1;z=choices.pop()
        else:missing.append(rows);return
        assert prime(z);ds,tail=child_domain(list(rows),(),z);ex=set(map(int,ds));old=set()
        if rows==P0+((T,16),):assert ex=={1,2,4,5,6} and tail==15;old={1,5,6}
        if rows==PB:
            assert ex==set(range(2,28,2))|{1,5,9,13,17,21,25};old={1,5,9,13,17,21,25}|set(range(14,28,2))
        inherited.extend((rows,z,h) for h in sorted(old))
        for h in sorted(ex-old):walk(rows+((z,h),))
    for f in (2,8,16,28):walk(P0+((T,f),))
    assert read==set(trees),'unexpected detached certificate(s)';print('accepted forest leaves',len(floors),'strict min floor',min(floors) if floors else None,'named legacy children',len(inherited),'remaining',len(missing),flush=True)
    print('OPEN (actual exponent tuples)',[tuple(e for _,e in rs) for rs in missing]);
    if full:assert where is None and not missing
    return missing
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--full',action='store_true');ap.add_argument('--first',type=int);args=ap.parse_args();check(json.loads(gzip.decompress((H/'Tree276.json.gz').read_bytes())),args.full,args.first)
