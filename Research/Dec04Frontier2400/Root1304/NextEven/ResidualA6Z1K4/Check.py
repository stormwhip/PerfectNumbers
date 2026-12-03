"""Exclude exactly (13,4):166:A6:Z1:K4 after replaying its inherited scope."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
U=runpy.run_path(str(H.parent/'Check.py'))
C,B,child_domain,exact_absence_bound,PrimeRegistry,load,req=(U[k] for k in
    ('C','B','child_domain','exact_absence_bound','PrimeRegistry','load','req'))


def verify(path):
    prior=U['verify'](H.parent/'Split166.json'); old,old_hash=load(H.parent/'Receipt.json')
    req(prior==old,'inherited certificate drift')
    rows=U['ROWS']; node=prior['result']; residual=[]
    for e in (6,1,4):
        q=node['pivot'];ds,tail=child_domain(rows,U['BAD'],q)
        req(str(e) in ds and e in node['open'] and list(map(int,ds))==node['domain'] and tail==node['tail'],
            'wrong exact residual scope')
        rows=ds[str(e)];residual.append(list(node['open']))
        node=node['children'].get(str(e))
    req(node is None and rows[-1]==(33549059558432987,4),'wrong target cell')
    obj,h=load(path); req(set(obj)=={'leaf','ecpp'},'malformed witness')
    r=PrimeRegistry(obj['ecpp']); used=set()
    def prime(q):
        if q>=2**64:used.add(q)
        return r(q)
    lf=obj['leaf'];req(set(lf)=={'roots','owners','head'},'malformed forest')
    rt,ed,head=(lf[k] for k in ('roots','owners','head'));s=C.State(rows)
    C.validate_forest(s,rt,ed,head,prime)
    a=C.Forest(s,rt,ed,head).lower()[0];b=exact_absence_bound(rows,rt,ed,head,U['BAD'],B)
    req(a==b and a>B,'forest proof is not strictly over bound')
    req(used==r.subjects,'unused ECPP subject')
    return {'exact_rows':[list(t) for t in rows],'inherited_sha256':old_hash,'packet_sha256':h,
            'roots':len(rt),'owners':len(ed),'floor':len(str(a))-1,'newly_closed_exact_exponents':[4],
            'remaining_under_A6_Z1':[e for e in residual[-1] if e!=4],
            'remaining_under_A6_Z2':prior['result']['children']['6']['children']['2']['open'],
            'new_complete':[],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Forest.json');req(r==load(H/'Receipt.json')[0],'cold replay differs from pinned receipt')
    print(json.dumps(r,indent=2))

if __name__=='__main__':main()
