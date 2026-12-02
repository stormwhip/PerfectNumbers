"""Close the sole exact residue of (13,4):136 by direct forest."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
T=runpy.run_path(str(H.parent/'Trailing12'/'Check.py'))
P=T['P']
C,B,child_domain,PrimeRegistry,load,req,exact_absence_bound=(T[k] for k in
    ('C','B','child_domain','PrimeRegistry','load','req','exact_absence_bound'))
FACTORS=(197,211)
ROOTS=(197,211,1097,3320566819,92415556026500867)


def verify(path):
    prior_dir=H.parent/'Trailing12'; prior,h0=load(prior_dir/'Receipt.json')
    req(prior==T['verify'](prior_dir/'Packet.json') and prior['remaining']==[6] and not prior['new_complete'],
        'inherited residual drift')
    ds,_=child_domain(P['ROWS'],P['BAD'],P['Q']);rows=ds['6'];st=C.State(rows)
    output=C.sigma(P['Q'],6)
    req(all(C.pc.prime64(q) and C.valuation(st.D,q)==1 for q in ROOTS) and
        all(C.valuation(output,q)==1 for q in FACTORS),'uncertified factor status')
    elig=[q for q in ROOTS if q%4==1 and all((q+1)%b for b in st.bad)]
    req(elig==[1097],'unexpected Euler eligibility')
    d,h=load(path);req(set(d)=={'forest','ecpp'},'wrong packet shape')
    pr=PrimeRegistry(d['ecpp']);used=set()
    def prime(q):
        if q>=2**64:used.add(q)
        return pr(q)
    f=d['forest'];req(set(f)=={'roots','owners','head'},'malformed forest')
    rt,ed,n=(f[k] for k in ('roots','owners','head'))
    req(tuple(sorted(rt))==ROOTS,'unexpected direct roots')
    C.validate_forest(st,rt,ed,n,prime)
    a=C.Forest(st,rt,ed,n).lower()[0];b=exact_absence_bound(rows,rt,ed,n,P['BAD'],B)
    req(a==b and a>B,'forest does not strictly exceed cap')
    req(used==pr.subjects,'unused ECPP proof')
    return {'key':[13,4],'first':136,'excluded_exact_exponent':6,'inherited_sha256':h0,'packet_sha256':h,
            'certified_sigma_factors':list(FACTORS),'untreated_quotient_digits':len(str(output//(197*211))),
            'roots':list(ROOTS),'eligible_euler_among_roots':elig,'owners':len(ed),'ecpp_subjects':len(used),
            'floor':len(str(a))-1,'remaining':[],'new_complete':[136],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Packet.json');req(r==load(H/'Receipt.json')[0],'pinned replay differs');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
