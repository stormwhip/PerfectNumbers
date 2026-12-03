"""Exact e12 exclusion composing the frozen f136 and e10 receipts."""
import json,runpy,sys
from math import prod
from pathlib import Path
H=Path(__file__).resolve().parent
T=runpy.run_path(str(H.parent/'Trailing10'/'Check.py'))
P=T['P']
C,B,child_domain,PrimeRegistry,load,req,exact_absence_bound=(P[k] for k in
    ('C','B','child_domain','PrimeRegistry','load','req','exact_absence_bound'))
FACTORS=(79,911,2237,3899767)


def verify(path):
    dependency=H.parent/'Trailing10'; prior,h0=load(dependency/'Receipt.json')
    req(prior==T['verify'](dependency/'Packet.json') and prior['remaining']==[6,12],'inherited residual drift')
    ds,_=child_domain(P['ROWS'],P['BAD'],P['Q']); rows=ds['12']; st=C.State(rows)
    output=C.sigma(P['Q'],12)
    req(all(C.pc.prime64(q) and C.valuation(output,q)==1 and C.valuation(st.D,q)==1 for q in FACTORS),
        'uncertified output factors')
    d,h=load(path);req(set(d)=={'forest','ecpp'},'wrong packet shape')
    pr=PrimeRegistry(d['ecpp']);used=set()
    def prime(q):
        if q>=2**64:used.add(q)
        return pr(q)
    f=d['forest'];req(set(f)=={'roots','owners','head'},'wrong forest shape')
    rt,ed,head=(f[k] for k in ('roots','owners','head'))
    C.validate_forest(st,rt,ed,head,prime)
    a=C.Forest(st,rt,ed,head).lower()[0];b=exact_absence_bound(rows,rt,ed,head,P['BAD'],B)
    req(a==b and a>B,'forest does not strictly exceed cap')
    req(used==pr.subjects,'unused ECPP subject')
    return {'key':[13,4],'first':136,'excluded_exact_exponent':12,'inherited_sha256':h0,'packet_sha256':h,
            'certified_sigma_factors':list(FACTORS),'untreated_quotient_digits':len(str(output//prod(FACTORS))),
            'floor':len(str(a))-1,'roots':len(rt),'owners':len(ed),'ecpp_subjects':len(used),'remaining':[6],
            'new_complete':[],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Packet.json');req(r==load(H/'Receipt.json')[0],'pinned replay differs');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
