"""Independently replay the new exact (13,4):150:42 descendants."""
import argparse
from pathlib import Path
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
OLD = HERE.parent/'Round3'
ROOT = R/'Dec04Frontier2400/Root1304'
U = runpy.run_path(str(ROOT/'F150/LowChildren/Check.py'))
C,B,domain,price,Registry,load,req=(U[k] for k in ('C','B','child_domain',
                'exact_absence_bound','PrimeRegistry','load','req'))
BAD = U['BAD']
P,Q = 20427169357741,9455489387
BASE=[(13,4),(30941,150),(498301,42)]


def replay(paths, cold=True):
    req(__debug__, 'do not use -O')
    if cold:
        prior=runpy.run_path(str(OLD/'RareReplay.py'))['replay'](OLD/'RareCertificate.json')
        req(prior==load(OLD/'RareReceipt.json')[0],'Round3 receipt changed')
    else:
        prior=load(OLD/'RareReceipt.json')[0]
    old=prior['splits']['150.42']
    req(prior['key']==[13,4] and len(prior['open_first'])==48 and
        prior['open_second']==[4,6,16,22,28,30,36,42,46],'wrong predecessor')
    req(old['pivot']==P and old['remaining']==[6,12],'predecessor primary complement')
    st=C.State(BASE)
    req(C.pc.prime64(P) and st.D%P==0, 'missing compulsory primary')
    ds,tail=domain(BASE,BAD,P)
    req(list(map(int,ds))==old['domain'] and tail==old['tail'],'primary coverage changed')
    next_ds={}
    for h in (6,12):
        rows=ds[str(h)]
        st=C.State(rows)
        req(C.pc.prime64(Q) and st.D%Q==0,'missing compulsory secondary')
        dd,tt=domain(rows,BAD,Q)
        sub=old['leaves'][str(h)]
        req(sub['pivot']==Q and sub['remaining']==[10] and sub['tail']==tt
            and sub['domain']==list(map(int,dd)), 'secondary coverage changed')
        next_ds[h]=dd['10']
    new={}
    for path in paths:
        data,digest=load(path)
        req(type(data) is dict and data.keys()=={'key','rows','forest','ecpp'} and data['key']==[13,4],
            'malformed proof')
        matched=[h for h,rows in next_ds.items() if data['rows']==[list(r) for r in rows]]
        req(len(matched)==1 and matched[0] not in new,'duplicate or wrong exact scope')
        h=matched[0];rows=next_ds[h]
        st=C.State(rows)
        req(not st.conflict and set(st.bad)==set(BAD),'wrong canonical scope')
        forest=data['forest']
        req(type(forest) is dict and set(forest)=={'roots','owners','head'},'malformed forest')
        roots,owners,head=(forest[k] for k in ('roots','owners','head'))
        reg=Registry(data['ecpp']);used=set()
        def prime(q):
            if q>=2**64:used.add(q)
            return reg(q)
        C.validate_forest(st,roots,owners,head,prime)
        a=C.Forest(st,roots,owners,head).lower()[0]
        req(a> B and a==price(rows,roots,owners,head,BAD,B),'non-strict or inconsistent bound')
        req(used==reg.subjects,'unused ECPP proof')
        new[h]=dict(rows=data['rows'],floor=len(str(a))-1,roots=len(roots),owners=len(owners),
                    ecpp=len(used),sha256=digest)
    local=sorted(set(old['remaining'])-new.keys())
    second=prior['open_second'] if local else [h for h in prior['open_second'] if h!=42]
    return dict(key=[13,4],shard='P13_I00002',new_exact=new,remaining_under_42=local,
                open_second=second,open_first=prior['open_first'],whole_key_closed=False)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('packets',nargs='*',type=Path,default=[HERE/'AlternativeProoffortyTwoSix.json',
                                                       HERE/'AlternativeProoffortyTwoTwelve.json'])
    p.add_argument('--scoped',action='store_true',help='trust pinned predecessor receipt instead of cold replay')
    args=p.parse_args()
    result=replay(args.packets,cold=not args.scoped)
    if args.packets==[HERE/'AlternativeProoffortyTwoSix.json',HERE/'AlternativeProoffortyTwoTwelve.json']:
        req(json.loads(json.dumps(result))==load(HERE/'AlternativeReceipt.json')[0],
            'frozen alternative receipt drift')
    print(json.dumps(result,indent=2))
