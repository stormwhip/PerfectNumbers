"""Replay the disjoint e=4 continuation of the (7,24):66:2 residue."""
import json,runpy,sys
from pathlib import Path

H=Path(__file__).resolve().parent
P=H.parent
D=runpy.run_path(str(P/'Deep66Further'/'Check.py'))
V=D['V']; C=V['C']; B=V['B']; Q=V['Q']; req=V['require']; children=V['child_domain']


def verify(path):
    earlier=D['verify'](P/'Deep66Further'/'Split2551.json')
    req(earlier['remaining_third_exponents']==[2,4,6] and earlier['fourth_12_closed'],
        'unexpected inherited residual')
    source,_=V['novel']['load'](P/'Novel'/'Split66.json')
    rows=[(7,24),(Q,66),(source['pivot'],2)]
    rows=children(rows,(19,),595311860829152636957)[0]['4']
    raw,hash_=V['novel']['load'](path)
    req(set(raw)=={'pivot','cases','ecpp'} and raw['pivot']==632591,'invalid exact split packet')
    p=raw['pivot']; st=C.State(rows); prime=V['PrimeRegistry'](raw['ecpp']);used=set()
    def prove(q):
        if q>=2**64:used.add(q)
        return prime(q)
    req(p not in st.rows and p not in st.bad and st.D%p==0 and prove(p), 'split is not forced prime')
    ds,tail=children(rows,(19,),p); cs=raw['cases'];leaves={}
    req(type(cs) is dict and cs and cs.keys()<=ds.keys(),'unexpected exact child')
    for e in sorted(cs,key=int):
        leaf=cs[e];req(set(leaf)=={'roots','owners','head'},'unexpected leaf fields')
        r,es,h=(leaf[k] for k in ('roots','owners','head'))
        req(type(r) is list and all(type(q) is int and q>2 for q in r) and type(es) is list
            and all(type(pair) is list and len(pair)==2 and all(type(q) is int and q>2 for q in pair) for pair in es),
            'invalid forest labels')
        rr=ds[e];s=C.State(rr);C.validate_forest(s,r,es,h,prove)
        a=C.Forest(s,r,es,h).lower()[0];b=V['exact_absence_bound'](rr,r,es,h,(19,),B)
        req(a==b and a>B,'both recurrences must give the same strict bound')
        leaves[e]={'floor':len(str(a))-1,'roots':len(r),'owners':len(es)}
    req(used==prime.subjects,'unused ECPP subject')
    remain=sorted(map(int,ds.keys()-cs.keys()))
    return {'scope':[66,2,4],'prior_continuation_sha256':earlier['packet_sha256'], 'packet_sha256':hash_,
            'pivot':p,'domain':list(map(int,ds)),'bare_tail':tail,'remaining':remain,'leaves':leaves,
            'complete_e4':not remain,'new_complete':[],'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Split632591.json')
    req(r==json.loads((H/'Receipt.json').read_bytes()),'replay differs from pinned receipt')
    print(json.dumps(r,indent=2))


if __name__=='__main__':main()
