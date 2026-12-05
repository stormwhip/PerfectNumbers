"""Cold partial h28 subtree replay. No omitted height is counted as excluded."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from EighteenTwentyEight import AXES,B,BASE,C,anchor,child_domain,derive,split_proof
from LowTwo import PrimeRegistry,exact_absence_bound,unique


def verify(path):
    assert __debug__
    sys.set_int_max_str_digits(0)
    raw=path.read_bytes(); p=json.loads(raw,object_pairs_hook=unique)
    assert p.keys()=={'scope','pivot','cases','ecpp'} and p['scope']==[7,24,2,18,28] and p['pivot']==2551
    prefix,_=anchor(); prefix=list(prefix)
    original,tail=child_domain(prefix,BASE,p['pivot'])
    arith=split_proof(p['pivot']); assert arith['domain']==list(map(int,original)) and arith['bare_tail']==tail
    assert not arith['budget_open'] and set(p['cases'])<=original.keys()-set(map(str,arith['excluded']))
    used=set()
    def prime(n):
        if n<2**64:return C.pc.prime64(n)
        z=str(n)
        if z not in used:
            assert PrimeRegistry({z:p['ecpp'][z]})(n)
            used.add(z)
        return True
    def loop(rows,inherited,node,depth):
        assert type(node) is dict and depth<=3
        bad,loc=derive(rows,inherited)
        if loc['reason']:
            assert not node
            return True,{'arithmetic':loc['reason']}
        if not node:return False,{}
        st=C.State(rows,absent=bad[1:]); assert not st.conflict
        if node.keys()=={'pivot','cases'}:
            q=node['pivot']; assert q not in dict(rows) and q not in bad and st.D%q==0 and prime(q)
            d,t=child_domain(rows,bad,q); assert node['cases'].keys()<=d.keys()
            prior,pt=child_domain(rows,inherited,q); assert d.keys()<=prior.keys() and pt==t
            res={h:loop(u,bad,node['cases'].get(h,{}),depth+1) for h,u in d.items()}
            rem=[int(h) for h,(closed,_) in res.items() if not closed]
            return not rem,{'pivot':q,'original':list(map(int,prior)),'bare_tail':t,'remaining':rem,
                            'ban_closed':sorted(map(int,prior.keys()-d.keys())),
                            'details':{h:z for h,(_,z) in res.items() if z}}
        assert node.keys()=={'roots','owners','head'}
        roots,owners,head=(node[k] for k in ('roots','owners','head'))
        assert type(roots) is list and type(owners) is list and 1<=head<=1024
        C.validate_forest(st,roots,owners,head,prime)
        a=C.Forest(st,roots,owners,head).lower()[0]
        b=exact_absence_bound(rows,roots,owners,head,bad,B)
        assert a==b and a>B
        return True,{'floor':len(str(a))-1}
    results={h:loop(u,BASE,p['cases'].get(h,{}),0) for h,u in original.items() if int(h) not in arith['excluded']}
    assert used==p['ecpp'].keys()
    remaining=[int(h) for h,(closed,_) in results.items() if not closed]
    return {'scope':p['scope'],'pivot':p['pivot'],'domain':list(map(int,original)),'bare_tail':tail,
            'arithmetic_closed':arith['excluded'],'other_closed':[int(h) for h,(c,_) in results.items() if c],
            'remaining':remaining,'details':{h:z for h,(_,z) in results.items() if z},
            'ecpp_subjects':len(used),'whole_third_closed':not remaining,'whole_second_closed':False,
            'sha256':sha256(raw).hexdigest()}


if __name__=='__main__':
    assert len(sys.argv)<=2
    print(json.dumps(verify(Path(sys.argv[1]) if len(sys.argv)==2 else HERE/'EighteenTwentyEightPacket.json'),indent=2))
