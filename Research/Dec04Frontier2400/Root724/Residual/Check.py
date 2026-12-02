"""Exact third-pivot replay under still-open (7,24) Novel children."""
import json
from pathlib import Path
import runpy
import sys

H=Path(__file__).resolve().parent
novel=runpy.run_path(str(H.parent/'Novel'/'Check.py'))
from Replay import C,Q,B,PrimeRegistry,domain,require,exact_absence_bound
from Recheck import child_domain


def check(path, inherited):
    d,digest=novel['load'](path)
    require(set(d)=={'first','second','pivot','cases','ecpp'}, 'unexpected third split fields')
    f,g,q=d['first'],d['second'],d['pivot']
    require(type(f) is int and type(g) is int and f in inherited and g in inherited[f]['open'],
            'third split outside open Novel child')
    require(type(q) is int and q>2,'invalid pivot')
    z=inherited[f]['pivot']; roots=[(7,24),(Q,f),(z,g)]; st=C.State(roots)
    prime=PrimeRegistry(d['ecpp']); used=set()
    def ptest(p):
        if p>=2**64:used.add(p)
        return prime(p)
    require(ptest(z) and ptest(q) and q not in st.rows and q not in st.bad and st.D%q==0,'unproved forced pivot')
    def forest(rows,leaf):
        require(set(leaf)=={'roots','owners','head'},'unexpected forest fields')
        r,ed,head=(leaf[k] for k in ('roots','owners','head'))
        require(type(r) is list and all(type(p) is int and p>2 for p in r)
                and type(ed) is list and all(type(pair) is list and len(pair)==2
                    and all(type(p) is int and p>2 for p in pair) for pair in ed),'invalid forest atoms')
        s=C.State(rows)
        require(not s.conflict and s.bad==(19,),'incorrect exact child')
        C.validate_forest(s,r,ed,head,ptest)
        a=C.Forest(s,r,ed,head).lower()[0]
        b=exact_absence_bound(rows,r,ed,head,(19,),B)
        require(a==b and a>B,'arithmetic replay not strictly closed')
        return {'floor':len(str(a))-1,'roots':len(r),'edges':len(ed)}

    def replay(rows,node,depth):
        if set(node)!={'pivot','cases'}:
            return forest(rows,node)
        require(depth<4,'split exceeds certified depth')
        pivot=node['pivot']; s=C.State(rows)
        require(type(pivot) is int and pivot>2 and pivot not in s.rows and pivot not in s.bad
                and ptest(pivot) and s.D%pivot==0,'invalid nested pivot')
        sub,end=child_domain(rows,(19,),pivot)
        require(node['cases'].keys()==sub.keys(),'nested split omits exact descendant')
        details=[{'k':int(k),**replay(sub[k],node['cases'][k],depth+1)} for k in sorted(sub,key=int)]
        return {'pivot':pivot,'domain':list(map(int,sub)), 'tail':end,'details':details}

    choices,tail=child_domain(roots,(19,),q); cases=d['cases']
    require(type(cases) is dict and cases and cases.keys()<=choices.keys(),'unexpected third exponent')
    limits=[{'e':int(e),**replay(choices[e],cases[e],0)} for e in sorted(cases,key=int)]
    require(used==prime.subjects,'registry has unused subjects')
    return {'f':f,'g':g,'pivot':q,'third_domain':list(map(int,choices)), 'bare_tail':tail,
            'remaining':sorted(map(int,choices.keys()-cases.keys())),
            'complete_child':cases.keys()==choices.keys(),'leaves':limits,'sha256':digest}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    paths=sorted(H.glob('Third*.json'))
    required={66,72,78}
    direct,_=domain()
    old={f:novel['check'](H.parent/'Novel'/f'Split{f}.json',set(direct)) for f in required}
    report=[check(p,old) for p in paths]
    pairs={(p['f'],p['g']) for p in report}
    require(len(pairs)==len(report),'duplicate exact second child')
    done={(p['f'],p['g']) for p in report if p['complete_child']}
    complete=sorted(f for f in old if all((f,g) in done for g in old[f]['open']))
    receipt={'new_complete':complete,'checked':report,'key_closed':False,'shards_claimed':0}
    require(json.loads(json.dumps(receipt))==json.loads((H/'Receipt.json').read_bytes()),'pinned residual receipt differs')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
