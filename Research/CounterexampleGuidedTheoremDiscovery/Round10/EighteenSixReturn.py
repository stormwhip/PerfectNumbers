"""Cold exact return/abundancy cuts on the forced g6:129641 split."""
import json
from math import prod
from pathlib import Path
import sys
from functools import cache

HERE=Path(__file__).resolve().parent
R4=HERE.parent/'Round4'
sys.path.insert(0,str(R4))
from LowSeven import B,C,Q,MAX_LEN,PrimeRegistry,child_domain,domain,least,over_two,sig,val
P=1459180622460730357595416187071631
Z=129641
SUPPORT=(43,71,2551,2801)


def input_return(rows,q,bans):
    """Exact repeat-base relaxation with at most one Euler return source."""
    assert 3**MAX_LEN>B and q>MAX_LEN
    X=prod(p**e for p,e in rows)
    gap=dict(rows)[q]-val(prod(sig(p,e) for p,e in rows),q)
    assert gap>=0
    cap=B//X
    ordinary={}; euler={}; cheapest={0:1}
    fixed=any(e%2 for p,e in rows)
    excluded=tuple(sorted({1,*bans,*dict(rows)}))
    for d in range(2,MAX_LEN+1):
        if (q-1)%d or (d%2==0 and (d%4==0 or fixed)):
            continue
        dest=ordinary if d%2 else euler
        for k in range(1,gap+1):
            r=least(q,d,k,bans,excluded,True)
            u=r**(d-1)
            if u>cap:break
            dest[k]=min(dest.get(k,cap+1),u)
    for j in range(1,gap+1):
        cheapest[j]=min([cap+1]+[v*cheapest[j-k] for k,v in ordinary.items() if k<=j])
    low=min([cheapest[gap]]+[v*cheapest[gap-k] for k,v in euler.items()])
    return {'quota':gap,'closed':low>cap,'ordinary_options':len(ordinary),'euler_options':len(euler),
            'floor_if_open':len(str(X*low))-1 if low<=cap else None}


def replay():
    assert __debug__ and 18 in domain()[0]
    root=[(7,24),(Q,18)]; s=C.State(root)
    assert s.D%P==0
    ecpp=json.loads((R4/'CompulsoryF18.json').read_bytes())['ecpp']
    assert PrimeRegistry({str(P):ecpp[str(P)]})(P)
    outer,tail=child_domain(root,(19,),P); rows=outer['6']
    assert all(C.pc.prime64(q) and C.State(rows).D%q==0 for q in (*SUPPORT,Z))
    ds,inner_tail=child_domain(rows,(19,),Z)
    closed={}; live={};
    for h,exact in ds.items():
        S=prod(sig(q,e) for q,e in exact)
        if h=='1':
            # The fixed Euler prime Z forces 3,17,31,41. If 3 has height
            # >=6 its own abundance is enough; heights 2 and 4 force 13
            # and 11 respectively, both necessarily ordinary as well.
            assert any(e%2 for q,e in exact)
            labels=(*SUPPORT,3,17,31,41)
            assert all(C.pc.prime64(q) and q not in dict(exact) and S%q==0 for q in labels)
            rest=[(q,2) for q in labels if q!=3]
            assert over_two([*exact,*rest,(3,6)])
            for e,q in ((2,13),(4,11)):
                assert C.pc.prime64(q) and q not in labels and q not in dict(exact) and sig(3,e)%q==0
                assert over_two([*exact,*rest,(3,e),(q,2)])
            closed[h]={'rule':'forced-3-exponent-abundancy','support':list(labels),'exact_small_heights':[2,4],'monotone_tail':6}
            continue
        forced={q for q in (*SUPPORT,3,5,11,13,17,23,31) if S%q==0 and q not in dict(exact)}
        assert all(C.pc.prime64(q) for q in forced)
        fixed=any(e%2 for q,e in exact)
        extra=[(q,max(val(S,q),2 if q%4==3 or fixed else 1)) for q in sorted(forced)]
        if over_two([*exact,*extra]):
            closed[h]={'rule':'abundancy','minimum_rows':extra};continue
        # Any forced companion prime which would make the product abundant
        # is forbidden for this exact child, with no trial-dependent support.
        bans=[19]
        for q in (3,5,11,13,17,23,31):
            if q not in forced and q not in dict(exact) and over_two([*exact,*extra,(q,2 if q%4==3 or fixed else 1)]):
                assert C.pc.prime64(q);bans.append(q)
        results={str(q):input_return(exact,q,tuple(bans)) for q in (Q,P,Z)}
        summary={'bans':bans,'prices':results}
        (closed if any(x['closed'] for x in results.values()) else live)[h]=summary
    return {'key':[7,24],'first':18,'pivot':P,'domain':list(map(int,outer)),'tail':tail,'second':6,
            'third_pivot':Z,'third_domain':list(map(int,ds)),'third_tail':inner_tail,
            'closed':closed,'open':live,'whole_second':not live,'assisted':True}


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    print(json.dumps(replay(),indent=2))
