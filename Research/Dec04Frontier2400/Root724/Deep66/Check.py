"""Cold-replay the stand-alone (7,24):66:2 residual forest evidence."""
import argparse
import json
from pathlib import Path
import runpy
import sys

H=Path(__file__).resolve().parent
P=H.parent
V=runpy.run_path(str(P/'Residual'/'Check.py'))


def verify(path):
    direct,_=V['domain']()
    source=P/'Novel'/'Split66.json'
    prior=V['novel']['check'](source,set(direct))
    V['require'](prior['open']==[2], 'expected exactly one previously open second exponent')
    packet=V['check'](path,{66:prior})
    V['require'](packet['f']==66 and packet['g']==2 and packet['pivot']==595311860829152636957,
                 'unexpected residual scope')
    report={'inherited_sha256':prior['sha256'],'packet':packet,
            'new_complete':[66] if packet['complete_child'] else [],'shards_claimed':0}
    subpath=path.with_name('E1.json')
    if subpath.exists():
        V['require'](1 in packet['remaining'],'fourth-pivot partial overlaps accepted third exponent')
        report['under_third_exponent_1']=fourth(subpath,prior,packet)
    return report


def fourth(path,prior,packet):
    d,digest=V['novel']['load'](path)
    req=V['require']; C=V['C']; Q=V['Q']; B=V['B']; prime=V['PrimeRegistry'](d['ecpp']); used=set()
    req(set(d)=={'pivot','cases','ecpp'} and d['pivot']==99218643471525439493,'unexpected fourth-pivot packet')
    rows=[(7,24),(Q,66),(prior['pivot'],2)]
    thirds,_=V['child_domain'](rows,(19,),packet['pivot']); rows=thirds['1']
    q=d['pivot']; st=C.State(rows)
    def prove(p):
        if p>=2**64:used.add(p)
        return prime(p)
    req(prove(q) and q not in st.rows and q not in st.bad and st.D%q==0,'uncertified fourth pivot')
    ds,tail=V['child_domain'](rows,(19,),q)
    cs=d['cases']; req(type(cs) is dict and cs and cs.keys()<ds.keys(),'fourth partial must be proper')
    out={}
    for e,case in sorted(cs.items(),key=lambda item:int(item[0])):
        req(set(case)=={'roots','owners','head'},'unexpected fourth-pivot forest fields')
        r,o,h=(case[k] for k in ('roots','owners','head'))
        req(type(r) is list and all(type(p) is int and p>2 for p in r)
            and type(o) is list and all(type(v) is list and len(v)==2 and
                all(type(p) is int and p>2 for p in v) for v in o),'invalid labels')
        s=C.State(ds[e]); C.validate_forest(s,r,o,h,prove)
        a=C.Forest(s,r,o,h).lower()[0]; b=V['exact_absence_bound'](ds[e],r,o,h,(19,),B)
        req(a==b and a>B,'fourth-pivot forest not strictly closed')
        out[e]={'floor':len(str(a))-1,'roots':len(r),'edges':len(o)}
    req(used==prime.subjects,'unused fourth-pivot ECPP proof')
    return {'pivot':q,'domain':list(map(int,ds)),'bare_tail':tail,'open':sorted(map(int,ds.keys()-cs.keys())),
            'leaves':out,'sha256':digest}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__);a.parse_args()
    report=verify(H/'Third66.json')
    V['require'](report==json.loads((H/'Receipt.json').read_bytes()),'cold replay differs from pinned receipt')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
