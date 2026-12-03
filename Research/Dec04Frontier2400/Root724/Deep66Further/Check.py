"""Cold replay the f66:g2:e1:k12 continuation without claiming f66 itself."""
import json
from pathlib import Path
import runpy
import sys

H=Path(__file__).resolve().parent
D=runpy.run_path(str(H.parent/'Deep66'/'Check.py'))
V=D['V']; req=V['require']; C=V['C']; Q=V['Q']; B=V['B']; children=V['child_domain']


def verify(path):
    previous=D['verify'](H.parent/'Deep66'/'Third66.json')
    old=previous['packet']; nxt=previous['under_third_exponent_1']
    req(old['remaining']==[1,2,4,6] and nxt['open']==[12], 'not the unique open descendant under e1')
    source=H.parent/'Novel'/'Split66.json'
    d,_=V['novel']['load'](source)
    rows=[(7,24),(Q,66),(d['pivot'],2)]
    rows=children(rows,(19,),old['pivot'])[0]['1']; rows=children(rows,(19,),nxt['pivot'])[0]['12']
    data,hash_=V['novel']['load'](path)
    req(set(data)=={'pivot','cases','ecpp'} and data['pivot']==2551,'incorrect continuation packet')
    pr=V['PrimeRegistry'](data['ecpp']); used=set()
    def prime(p):
        if p>=2**64:used.add(p)
        return pr(p)
    q=data['pivot']; st=C.State(rows)
    req(prime(q) and q not in st.rows and q not in st.bad and st.D%q==0,'uncertified forced continuation pivot')
    ds,tail=children(rows,(19,),q); cs=data['cases']
    req(type(cs) is dict and cs and cs.keys()<=ds.keys(),'invalid continuation exponent')
    details={}
    for e in sorted(cs,key=int):
        r=cs[e]; req(set(r)=={'roots','owners','head'},'incorrect leaf fields')
        roots,owners,head=(r[k] for k in ('roots','owners','head'))
        req(type(roots) is list and all(type(p) is int and p>2 for p in roots)
            and type(owners) is list and all(type(pair) is list and len(pair)==2
                and all(type(p) is int and p>2 for p in pair) for pair in owners),'invalid forest labels')
        child=ds[e]; state=C.State(child); C.validate_forest(state,roots,owners,head,prime)
        a=C.Forest(state,roots,owners,head).lower()[0]
        b=V['exact_absence_bound'](child,roots,owners,head,(19,),B)
        req(a==b and a>B,'continuation is not a strict forest bound')
        details[e]={'floor':len(str(a))-1,'roots':len(roots),'owners':len(owners)}
    req(used==pr.subjects,'unused ECPP subject')
    missing=sorted(map(int,ds.keys()-cs.keys()))
    return {'prior_third_sha256':old['sha256'],'prior_fourth_sha256':nxt['sha256'],'packet_sha256':hash_,
            'scope':[66,2,1,12],'pivot':q,'domain':list(map(int,ds)),'bare_tail':tail,
            'leaves':details,'open':missing,'fourth_12_closed':not missing,
            'remaining_third_exponents':[2,4,6] if not missing else old['remaining'],
            'new_complete':[],'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Split2551.json')
    req(r==json.loads((H/'Receipt.json').read_bytes()),'cold replay differs from pinned receipt')
    print(json.dumps(r,indent=2))


if __name__=='__main__':main()
