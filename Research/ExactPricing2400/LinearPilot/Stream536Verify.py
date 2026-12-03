"""Trusted input derivation and bounded native comparisons. No full CLI runner."""
import argparse,subprocess,sys
from pathlib import Path
from math import gcd,prod
from bisect import bisect_left,bisect_right
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Stream536Plan import F,X,Y,LO,HI,PAIR_CAP,LIST_CAP,allowed_power,need,stream
from Integer537Plan import partitions, Q as PRIOR_Q, FRAC_PIN
from Delta538 import census,partition,R,C7,pinned_json
from Integer537 import scope, MASS_PIN

Q=10**536;K=10**148
PIN='b935943ec49a296398c107444eb8fb6acc9324ce2c617fed96ff90e83ae727d7'
EXTRA=(421,449,463,491,547,617,631,659,673,701)


def alphabet(p):
    if p==538:return [1]
    if p==49:
        v=allowed_power(F.A,7,1,7);need(v==[6,10,16,33,39,43],'c7 mod49 classes');return v
    need(p in F.P and F.A%p!=0 and (p-1)%7==0,'invalid c7 modulus')
    v=[u for u in range(1,p) if pow(F.A*pow(u,-1,p)%p,(p-1)//7,p)==1]
    need(len(v)==(p-1)//7,'invalid c7 class count');return v


def packet(lo,hi,xf,yf,ef,cap,bins):
    groups=(xf,yf,ef);counts=[prod(len(v) for _,v in f) for f in groups[:2]]
    ms=[p for f in groups for p,_ in f];a,b=[prod(p for p,_ in f) for f in groups[:2]]
    need(0<=lo<=hi<a*b<2**124 and all(1<m<2**62 for m in (a,b)),'unsafe arithmetic window')
    for i,p in enumerate(ms):need(all(gcd(p,q)==1 for q in ms[:i]),'overlapping trusted moduli')
    alpha=[sum(len(v) for _,v in f) for f in groups]
    need(0<cap<=PAIR_CAP and 0<counts[0]<=100_000_000 and 0<bins<=65536 and
         counts[1]+bins+1+sum(alpha)+4*max(alpha[:2])+1024<=LIST_CAP,'trusted resource cap')
    lines=[' '.join(map(str,(lo,hi,cap,*counts,*map(len,groups),bins)))]+[' '.join(map(str,(p,len(v),*v))) for f in groups for p,v in f]
    return '\n'.join(lines)+'\n'


def frozen_scope():
    older=partitions();previous,tasks,_=scope()
    d=pinned_json('Budget147Q537Delta.json',PIN)
    from Delta538 import jsonable
    need(d['Q']==str(PRIOR_Q) and d['K']==str(10**147) and d['base']==FRAC_PIN and d['mass_pin']==MASS_PIN and
         d['cap']==PAIR_CAP and d['list_cap']==LIST_CAP and d['partition']==jsonable(previous),'integer receipt scope')
    mapped=[]
    for row in d['tests']:
        key=tuple(row['key']);lo,hi=row['interval'];r=row['result']
        need(key[2]==row['power'] and r['excluded'] is True and 0<=r['tested']<=r['candidates']<=PAIR_CAP and sum(row['lists'])<=LIST_CAP,
             'invalid integer receipt result')
        mapped.append((key,lo,hi))
    need(mapped==tasks,'integer receipt gaps changed')
    # Prior aligned prefixes come from the parts' proven cover, which is clipped
    # to current requested windows; carry all un-clipped published predecessors.
    from Delta539 import previous as q540, checked_previous,prepare,REF539
    _,base=q540();base=checked_previous(pinned_json('Budget145Q539Delta.json',REF539),base)
    _,p538,_,_=prepare()
    from Delta538 import inventory
    _,pf,_=inventory();old=base.copy()
    for p in [*p538,*pf,*older,*previous]:
        k=p['key'];l,h=p['interval'];need(l==R,'unaligned prefix');old[k]=(R,max(h,old.get(k,(R,R-1))[1]))
    parts=partition(old,census(Q,K))
    gaps=[(p['key'],lo,hi) for p in parts for lo,hi in p['gaps']]
    need(len(parts)==17 and len(gaps)==15 and [g for g in gaps if g[0]==C7]==[(C7,LO,HI)],'Q536 resource/supplier scope')
    # census() establishes the full-source parity/valuation and applies corrected K_A.
    return parts,gaps


def bounded_input():
    frozen_scope()
    return packet(LO,HI,*[[(p,alphabet(p)) for p in group] for group in (X,Y,EXTRA)],PAIR_CAP,65536)


def native(exe,data):
    r=subprocess.run([str(exe),'--small'],input=data,text=True,capture_output=True,check=True)
    rows=r.stdout.splitlines();last=rows.pop().split();need(last[0]=='COMPLETE' and len(last)==8,'native receipt format')
    nums=[]
    for row in rows:
        tag,n=row.split();need(tag=='N','native unexpected line');nums.append(int(n))
    need(len(nums)==int(last[2]) and len(set(nums))==len(nums),'native missing or duplicate output')
    return nums,list(map(int,last[1:]))


def weighted(lo,hi,xf,yf,ef):
    # Old globally weighted representation, independently count primary pairs.
    a,xs=stream(xf);b,ys=stream(yf);m=a*b
    u=b*pow(b,-1,a);v=a*pow(a,-1,b);yy=sorted(y*v%m for y in ys);ns=[];count=0
    for x in xs:
        x=x*u%m
        for w in (0,m):
            i=bisect_left(yy,lo+w-x);j=bisect_right(yy,hi+w-x);count+=j-i
            for k in range(i,j):
                n=x+yy[k]-w
                if all(n%p in vals for p,vals in ef):ns.append(n)
    return sorted(ns),count


def controls(exe):
    xf=((3,[0,2]),(5,[0,3,4]));yf=((7,[0,1,5,6]),);ef=((11,[0,1,2,4,6,7,8]),)
    for lo,hi in [(0,104),(4,4),(0,0),(104,104),(3,51),(43,103),(80,85)]:
        data=packet(lo,hi,xf,yf,ef,100,4);out,stats=native(exe,data)
        ref=[n for n in range(lo,hi+1) if all(n%p in v for p,v in (*xf,*yf,*ef))]
        want,count=weighted(lo,hi,xf,yf,ef)
        need(sorted(out)==want==ref and stats[0]==count and stats[2]==6,'synthetic mismatch')
    # Two resident factors are essential: a CRT wrap modulo b must not
    # decrement the resident's key y/a (mod b). Singleton window at y=1:
    # 1=10+6-15 from the (3,5) idempotents; x=1 mod 2.
    wrap=packet(1,1,((2,[1]),),((3,[1]),(5,[1])),(),2,4)
    out,stats=native(exe,wrap)
    need(out==[1] and stats[:2]==[1,1],'resident modulus wrap lost the actual endpoint')
    edge=((3,[0,2]),);edge2=((5,[0,4]),)
    out,stats=native(exe,packet(0,14,edge,edge2,(),10,4))
    need(sorted(out)==[0,5,9,14] and stats[0]==4 and stats[1]==4,'full-period endpoint duplicate or loss')
    base=packet(0,104,xf,yf,ef,1,4)
    bad=[(base,'actual primary pair cap'),(base.replace('0 104 1 6 4','0 104 0 6 4'),'zero pair cap'),(base.replace('3 2 0 2','3 2 0 0'),'duplicate alphabet'),
         (base.replace('7 4 0 1 5 6','15 4 0 1 5 6'),'overlapping moduli'),
         (base.replace('0 104 1 6 4','0 104 1 7 4'),'cardinalities'),
         (base.replace('0 104 1 6 4','0 105 1 6 4'),'interval'),
         (base+'\n1\n','unexpected trailing')]
    for data,msg in bad:
        r=subprocess.run([str(exe),'--small'],input=data,text=True,capture_output=True)
        need(r.returncode!=0 and 'COMPLETE' not in r.stdout and msg in r.stderr,'native wrong rejection '+msg+': '+r.stderr)
    # True c7 alphabets on a 180,000-integer mini-interval from the target.
    groups=((538,29,71,197,211),(49,43,113,127),(281,))
    filters=[[(p,alphabet(p)) for p in seq] for seq in groups]
    primary=prod((*groups[0],*groups[1]));shift=(LO//primary)*primary
    lo,hi=LO-shift,LO+179999-shift
    need(hi<primary,'mini window crosses primary period')
    # c7 primary classes are unchanged; translate the secondary class by exactly shift.
    shifted=[*filters[:2],[(p,[(r-shift)%p for r in c]) for p,c in filters[2]]]
    data=packet(lo,hi,*shifted,150000,4096);out,stats=native(exe,data)
    want,count=weighted(lo,hi,*shifted)
    brute=[n-shift for n in range(LO,LO+180000) if all(n%p in c for g in filters for p,c in g)]
    need(sorted(out)==want==brute and stats[0]==count and stats[2]==prod(len(c) for _,c in filters[0]),'actual mini scope mismatch')
    # Use a weaker real filter for a nonempty direct comparison in the same window.
    strong=stats
    filters=[[(p,alphabet(p)) for p in seq] for seq in ((538,29),(49,),(43,))]
    primary=538*29*49;shift=LO//primary*primary;lo=LO-shift;hi=min(primary-1,lo+179999)
    shifted=[*filters[:2],[(p,[(r-shift)%p for r in c]) for p,c in filters[2]]]
    out,stats=native(exe,packet(lo,hi,*shifted,150000,64));want,count=weighted(lo,hi,*shifted)
    brute=[n-shift for n in range(lo+shift,hi+shift+1) if all(n%p in c for g in filters for p,c in g)]
    need(sorted(out)==want==brute and stats[0]==count>0,'weak real mini mismatch')
    print('PASS native synthetic bounds/uniqueness/rejections; strong mini',strong[:2],'; weak mini',stats[:2])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--small',type=Path);p.add_argument('--scope-only',action='store_true');args=p.parse_args()
    if args.scope_only:
        b=bounded_input();print('PASS reconstructed Q536 inventory and trusted input dimensions',len(b))
    if args.small:controls(args.small.resolve())
    need(args.small or args.scope_only,'no full runner')
