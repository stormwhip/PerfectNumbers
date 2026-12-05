"""Replay new exact (13,4):150 leaves and compose the predecessor complement."""
import argparse
from pathlib import Path
import runpy
import sys
import json

H=Path(__file__).resolve().parent
A=runpy.run_path(str(H.parent/'Round9/AlternativeReplay.py'))
C,B,domain,price,Registry,load,req,BAD=(A[k] for k in ('C','B','domain','price','Registry','load','req','BAD'))
P=18132126970886254222432971875539168655328508228949351
Q=6238738000693961756401718337214853
BASE=[(13,4),(30941,150)]


def replay(paths,cold=True):
    req(__debug__,'run without -O')
    previous=H.parent/'Round9'
    earlier=A['replay']([previous/'AlternativeProoffortyTwoSix.json',previous/'AlternativeProoffortyTwoTwelve.json'],cold=cold)
    req(json.loads(json.dumps(earlier))==load(previous/'AlternativeReceipt.json')[0], 'Round9 receipt drift')
    rare=load(H.parent/'Round3/RareReceipt.json')[0]
    req(len(earlier['open_first'])==48 and earlier['open_second']==[4,6,16,22,28,30,36,46], 'wrong predecessor')
    base_axes,tail=domain(BASE,BAD,498301)
    req(498301 not in dict(BASE) and C.pc.prime64(498301) and C.State(BASE).D%498301==0
        and list(map(int,base_axes))==rare['second_domain'] and tail==rare['second_tail'], 'second axis changed')
    witness=load(H.parent/'Round3/RareCertificate.json')[0]
    historic=load(A['ROOT']/'F150/LowChildren/Packet.json')[0]
    pr=Registry(historic['ecpp']); pr2=Registry(witness['ecpp'])
    under16=base_axes['16']
    req(C.State(under16).D%P==0 and pr(P), 'primary forced prime')
    primary,pt=domain(under16,BAD,P)
    r=load(A['ROOT']/'F150/LowChildren/Receipt.json')[0]['children']['16']
    req(r['pivot']==P and r['domain']==list(map(int,primary)) and r['tail']==pt and r['remaining']==[2,4]
        and '150.16.4' in rare['direct'],'wrong third complement')
    req(C.State(primary['2']).D%Q==0 and pr2(Q),'secondary forced prime')
    deeper,dt=domain(primary['2'],BAD,Q)
    rr=rare['splits']['150.16.2']
    req(rr['pivot']==Q and rr['domain']==list(map(int,deeper)) and rr['tail']==dt and rr['remaining']==[2],
        'wrong fourth complement')
    scopes={**{h:base_axes[str(h)] for h in earlier['open_second'] if h!=16},16:deeper['2']}
    results={}
    for path in paths:
        data,sha=load(path)
        req(set(data)=={'key','rows','forest','ecpp'} and data['key']==[13,4],'bad packet')
        matches=[h for h,s in scopes.items() if data['rows']==[list(x) for x in s]]
        req(len(matches)==1 and str(matches[0]) not in results,'not a distinct original open scope')
        k=matches[0];rows=scopes[k];st=C.State(rows)
        req(not st.conflict and set(st.bad)==set(BAD),'wrong canonical scope')
        f=data['forest'];req(set(f)=={'roots','owners','head'},'not a forest')
        roots,owners,head=(f[n] for n in ('roots','owners','head'))
        r=Registry(data['ecpp']);used=set()
        def prime(p):
            if p>=2**64:used.add(p)
            return r(p)
        C.validate_forest(st,roots,owners,head,prime)
        a=C.Forest(st,roots,owners,head).lower()[0]
        req(a>B and a==price(rows,roots,owners,head,BAD,B),'non-strict or inconsistent bound')
        req(used==r.subjects,'unused ECPP proof')
        results[str(k)]=dict(rows=data['rows'],floor=len(str(a))-1,roots=len(roots),owners=len(owners),
                             ecpp=len(used),sha256=sha)
    rem=sorted(set(earlier['open_second'])-set(map(int,results)))
    open_first=sorted(set(earlier['open_first'])-({150} if not rem else set()))
    return dict(key=[13,4],shard='P13_I00002',new_second=sorted(map(int,results)),proofs=results,
                open_second=rem,open_first=open_first,whole_key_closed=not open_first)


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    default=[H/f'AlternativeProof{name}.json' for name in ('h6','sixteen','h22','h28','h46')]
    p.add_argument('packets',type=Path,nargs='*',default=default)
    p.add_argument('--scoped',action='store_true')
    args=p.parse_args()
    result=replay(args.packets,cold=not args.scoped)
    if args.packets==default:
        req(result==load(H/'AlternativeReceipt.json')[0],'frozen receipt mismatch')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
