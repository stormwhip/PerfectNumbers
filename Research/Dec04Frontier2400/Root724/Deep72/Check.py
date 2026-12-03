"""Check the exact (7,24):72:4 completion against immutable earlier coverage."""
import json,runpy,sys
from functools import cache
from math import prod
from pathlib import Path

H=Path(__file__).resolve().parent
P=H.parent
V=runpy.run_path(str(P/'Residual'/'Check.py'))
C,Q,B,require=map(V.__getitem__,('C','Q','B','require'))
child_domain=V['child_domain']; novel=V['novel']
PREFIX=[(7,24),(Q,72),(1134853729106165863591,4),(2105593313,6)]


def verify(path, *, allow_partial=False):
    live,_=V['domain']()
    old={72:novel['check'](P/'Novel'/'Split72.json',set(live))}
    sides={g:V['check'](P/'Residual'/f'Third72-{g}.json',old) for g in (4,6)}
    require(old[72]['open']==[4,6] and sides[6]['complete_child'] and sides[4]['remaining']==[6]
            and sides[4]['pivot']==PREFIX[-1][0] and old[72]['pivot']==PREFIX[-2][0],
            'earlier exact coverage is not the expected disjoint partition')
    packet,digest=novel['load'](path)
    require(set(packet)=={'tree','ecpp'},'bad packet fields')
    prime=V['PrimeRegistry'](packet['ecpp']); used=set()
    @cache
    def prove(p):
        if p>=2**64: used.add(p)
        return prime(p)
    require(all(C.pc.prime64(p) for p in (7,Q,PREFIX[-1][0])),'invalid fixed prefix base')
    # The one large prefix base is already independently certified by both earlier replays.
    def walk(rows, node, depth, partial=False):
        require(type(node) is dict and depth<=9,'malformed or deep proof')
        st=C.State(rows)
        require(not st.conflict and st.bad==(19,),'invalid exact prefix')
        if set(node)=={'pivot','cases'}:
            q,cs=node['pivot'],node['cases']
            require(type(q) is int and q>2 and q not in st.rows and q not in st.bad
                    and st.D%q==0 and prove(q),'pivot is not a certified forced prime')
            live,tail=child_domain(rows,(19,),q)
            require(type(cs) is dict and (cs.keys()<=live.keys() if partial else cs.keys()==live.keys()),
                    'split omits exact descendant or includes impossible exponent')
            details={k:walk(live[k],cs[k],depth+1) for k in sorted(cs,key=int)}
            return {'pivot':q,'tail':tail,'open':sorted(map(int,live.keys()-cs.keys())),
                    'children':details,'leaf_count':sum(r['leaf_count'] for r in details.values())}
        if set(node)=={'abundance'}:
            ps=node['abundance']
            require(type(ps) is list and ps and all(type(p) is int and p>2 and p not in st.rows and p not in st.bad
                    and prove(p) and st.D%p==0 for p in ps) and len(set(ps))==len(ps),
                    'abundance witness must use distinct forced primes outside exact rows')
            # These are lower valuations, not additional exact components.
            atoms=[(p,C.valuation(st.D,p)) for p in ps]
            atoms=rows+atoms
            up=prod(C.sigma(p,e) for p,e in atoms); down=prod(p**e for p,e in atoms)
            require(up>2*down,'strict abundance witness does not exceed 2')
            return {'abundance':ps,'min_exponents':{str(p):C.valuation(st.D,p) for p in ps},
                    'excess_floor_billionths':(up-2*down)*10**9//down,'leaf_count':1}
        require(set(node)=={'roots','owners','head'},'invalid forest keys')
        r,ed,head=(node[k] for k in ('roots','owners','head'))
        require(type(r) is list and all(type(p) is int and p>2 for p in r)
                and type(ed) is list and all(type(e) is list and len(e)==2 and
                    all(type(p) is int and p>2 for p in e) for e in ed),'invalid forest labels')
        C.validate_forest(st,r,ed,head,prove)
        a=C.Forest(st,r,ed,head).lower()[0]
        b=V['exact_absence_bound'](rows,r,ed,head,(19,),B)
        require(a==b and a>B,'both integer recurrences must agree strictly above 10^2400')
        return {'floor':len(str(a))-1,'leaf_count':1}
    result=walk(PREFIX,packet['tree'],0,partial=allow_partial)
    require('open' in result and used==prime.subjects,'no regenerated split or unused primality subjects')
    complete=not result['open']
    return {'f':72,'g':4,'third':6,'sha256':digest,'result':result,
            'new_complete':[72] if complete else [], 'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    result=verify(H/'Completion.json')
    require(result['new_complete']==[72],'completion omits a directly live exact child')
    require(result==json.loads((H/'Receipt.json').read_bytes()),'cold replay differs from pinned receipt')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
