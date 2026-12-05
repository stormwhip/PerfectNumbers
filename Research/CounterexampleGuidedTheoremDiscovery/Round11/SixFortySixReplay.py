"""Cold exact split replay only for f18:g6:h46."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round10'))
from EighteenSixReplay import C,Q,child_domain,derive_absences,fourth_closed
from EighteenSixReturn import B,P,Z,domain,PrimeRegistry,sig
from AutoAbsence import exact_absence_bound,unique


def anchor():
    assert __debug__ and 18 in domain()[0]
    root=[(7,24),(Q,18)]; assert C.State(root).D%P==0
    ecpp=json.loads((HERE.parent/'Round4/CompulsoryF18.json').read_bytes())['ecpp']
    assert PrimeRegistry({str(P):ecpp[str(P)]})(P)
    parent=child_domain(root,(19,),P)[0]['6']
    assert C.pc.prime64(Z) and C.State(parent).D%Z==0
    ds,t=child_domain(parent,(19,),Z); assert len(ds)==100 and t==299
    rr=ds['46']; assert not derive_absences(rr)
    assert C.pc.prime64(1223) and sig(Z,46)%1223==0
    return rr


def replay(path):
    sys.set_int_max_str_digits(0)
    raw=path.read_bytes(); p=json.loads(raw,object_pairs_hook=unique)
    assert p.keys()=={'scope','proof','ecpp'} and p['scope']==[7,24,18,6,46]
    used=set()
    def prime(q):
        if q<2**64:return C.pc.prime64(q)
        k=str(q)
        if k not in used:
            assert PrimeRegistry({k:p['ecpp'][k]})(q)
            used.add(k)
        return True
    def loop(rows, node, inherited, pivot_above, depth):
        assert depth<=4
        if node is None and fourth_closed(rows,pivot_above):
            return {'arithmetic':True},[]
        absences=derive_absences(rows)
        assert len(absences)<2
        bad=(19,)+tuple(sorted(set(inherited[1:])|set(absences)))
        if node is None:return {},[[]]
        st=C.State(rows,absent=bad[1:]); assert not st.conflict
        if node.keys()=={'pivot','cases'}:
            q=node['pivot']; case=node['cases']
            assert q not in dict(rows) and q not in bad and st.D%q==0 and prime(q)
            ds,t=child_domain(rows,bad,q); baseline,u=child_domain(rows,inherited,q)
            assert t==u and ds.keys()<=baseline.keys() and case.keys()<=ds.keys()
            stats={}; remain=[]
            for k,rr in ds.items():
                result,missing=loop(rr,case.get(k),bad,q,depth+1)
                if result:stats[k]=result
                remain.extend([[(q,int(k)),*m] for m in missing])
            return {'pivot':q,'baseline':list(map(int,baseline)),'tail':t,'cases':stats,
                    'absent_closed':sorted(map(int,baseline.keys()-ds.keys()))},remain
        assert node.keys()=={'roots','owners','head'}
        roots,edges,h=(node[x] for x in ('roots','owners','head'))
        assert 1<=h<=1024
        C.validate_forest(st,roots,edges,h,prime)
        a=C.Forest(st,roots,edges,h).lower()[0]; b=exact_absence_bound(rows,roots,edges,h,bad,B)
        assert a==b and a>B
        return {'floor':len(str(a))-1},[]
    result,remainders=loop(anchor(),p['proof'],(19,),Z,0)
    assert used==p['ecpp'].keys()
    return {'scope':p['scope'],'proof':result,'remaining':remainders,'whole_third_closed':not remainders,
            'ecpp_subjects':len(used),'sha256':sha256(raw).hexdigest()}


if __name__=='__main__':
    assert len(sys.argv)<=2
    print(json.dumps(replay(Path(sys.argv[1]) if len(sys.argv)==2 else HERE/'SixFortySixPacket.json'),indent=2))
