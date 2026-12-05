"""Cold combine same-axis f18:g6 forests with independently rederived arithmetic cuts."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Round7')]
from AutoAbsence import verify,require,derive_absences,child_domain,C,Q
from EighteenSixReturn import replay as arithmetic, input_return, over_two, sig, val, MAX_LEN
from math import prod


def fourth_closed(rows, q):
    if set(derive_absences(rows))=={3,5}:
        return True
    S=prod(sig(z,e) for z,e in rows); fixed=any(e%2 for z,e in rows)
    names=(3,5,11,13,17,23,31,41,43,71,2551,2801)
    require(all(C.pc.prime64(p) for p in names),'invalid support labels')
    ext=[(p,max(val(S,p),2 if fixed or p%4==3 else 1)) for p in names if p not in dict(rows) and S%p==0]
    if over_two(rows+ext):return True
    if q<=MAX_LEN:return False
    bans=(19,)+tuple(p for p in names if p not in dict(rows) and S%p and over_two(rows+ext+[(p,2 if fixed or p%4==3 else 1)]))
    return input_return(rows,q,bans)['closed']


def replay(path):
    a=arithmetic(); r=verify(path); root=r['proof']
    top=(root['pivot'],root['domain'],root['tail']); want=(a['pivot'],a['domain'],a['tail'])
    require(r['key']==a['key'] and r['first']==18 and top==want and set(root['cases'])=={'6'},'wrong exact second scope')
    node=root['cases']['6']; exact=(node['pivot'],node['domain'],node['tail'])
    require(exact==(a['third_pivot'],a['third_domain'],a['third_tail']),'incompatible third axis')
    for h in a['closed']:
        node['cases'].setdefault(h,{'strict_arithmetic':True})
    node['missing']=[h for h in node['missing'] if str(h) not in a['closed']]
    r['open_paths']=[p for p in r['open_paths'] if not(len(p)==2 and tuple(p[0])==(a['pivot'],6)
                                                          and p[1][0]==a['third_pivot'] and str(p[1][1]) in a['closed'])]
    parent=child_domain([(7,24),(Q,18)],(19,),a['pivot'])[0]['6']
    third=child_domain(parent,(19,),a['third_pivot'])[0]
    extra=[]
    for h,inner in node['cases'].items():
        if 'pivot' not in inner:continue
        q=inner['pivot']; sub,_=child_domain(third[h],tuple(inner.get('active_absent',[19])),q)
        for k,rr in sub.items():
            if k in inner['cases'] or not fourth_closed(rr,q):continue
            inner['cases'][k]={'strict_arithmetic':True};extra.append(tuple(map(tuple,rr[2:])))
        inner['missing']=[k for k in inner['missing'] if str(k) not in inner['cases']]
    r['open_paths']=[p for p in r['open_paths'] if tuple(map(tuple,p)) not in extra]
    r['new_complete']=[18] if not r['open_paths'] else []
    r['whole_second']=not any(tuple(p[0])==(a['pivot'],6) for p in r['open_paths'])
    r['remaining_under_g6']=[p[1:] for p in r['open_paths'] if tuple(p[0])==(a['pivot'],6)]
    r['arithmetic_fourth_paths']=extra;r['arithmetic_heights']=list(map(int,a['closed']))
    return r


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('packet',type=Path)
    print(json.dumps(replay(p.parse_args().packet),indent=2))
