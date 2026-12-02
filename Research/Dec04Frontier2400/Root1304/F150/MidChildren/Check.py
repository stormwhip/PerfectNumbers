"""Direct forest for one or more previously open f150 middle children."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
L=runpy.run_path(str(H.parent/'LowChildren'/'Check.py'))
C,B,child_domain,exact_absence_bound,PrimeRegistry,load,req=(L[k] for k in
    ('C','B','child_domain','exact_absence_bound','PrimeRegistry','load','req'))


def verify(path):
    prior=H.parent/'LowChildren'; old,h0=load(prior/'Receipt.json')
    req(old==L['verify'](prior/'Packet.json') and not old['new_complete'],'inherited proof drift')
    d,h=load(path);cs=d.get('cases')
    req(set(d)=={'cases','ecpp'} and type(cs) is dict and cs.keys()<={'22','24','28'},'invalid exact scope')
    ds,_=child_domain(L['ROWS'],L['BAD'],L['Q']); pr=PrimeRegistry(d['ecpp']);seen=set()
    def prime(q):
        if q>=2**64:seen.add(q)
        return pr(q)
    leaves={}
    for e in sorted(cs,key=int):
        req(e in ds and int(e) in old['remaining'],'not an inherited open exact child')
        lf=cs[e];req(type(lf) is dict and set(lf)=={'roots','owners','head'},'invalid forest shape')
        rt,ed,n=(lf[k] for k in ('roots','owners','head')); rows=ds[e]; s=C.State(rows)
        C.validate_forest(s,rt,ed,n,prime)
        a=C.Forest(s,rt,ed,n).lower()[0]; b=exact_absence_bound(rows,rt,ed,n,L['BAD'],B)
        req(a==b and a>B,'non-strict or inconsistent forest')
        leaves[e]={'floor':len(str(a))-1,'roots':len(rt),'owners':len(ed)}
    req(seen==pr.subjects,'unused ECPP')
    new=list(map(int,leaves));rem=sorted(set(old['remaining'])-set(new))
    return {'key':[13,4],'first':150,'inherited_sha256':h0,'packet_sha256':h,'leaves':leaves,'new_exact':new,
            'remaining':rem,'complete_exact_count':27-len(rem),'new_complete':[],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Packet.json');req(r==load(H/'Receipt.json')[0],'pinned replay differs');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
