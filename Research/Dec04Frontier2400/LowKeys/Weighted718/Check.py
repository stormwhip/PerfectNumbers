"""Exact, read-only same-forest comparison for three open (7,18) firsts."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent; R=H.parents[2]
L=runpy.run_path(str(H.parent/'Replay.py'))
sys.path[:0]=[str(R/'AstraFinalAfternoon2400'/'Overnight7ThirtyFour'),str(R/'ExactPricing2400')]
from Recheck import C,B,exact_absence_bound
from Pricing import State,Dual,Q,logn
from BigPrime import PrimeRegistry


def req(x,msg):
    if not x:raise ValueError(msg)


def interval(lo,hi):
    d,e=logn(10);d*=Q;e*=Q
    return [lo*10**6//(e if lo>=0 else d),-((-hi*10**6)//(d if hi>=0 else e))]


def replay(packet):
    whole,residual,_,_=L['verify_7_history']()
    req(len(whole)==44 and sorted(packet)==['42','46','58'] and all(int(k) in residual for k in packet),'wrong historical scope')
    expected=[(Q,[0,0],False),(Q,[0,0],True),(Q-512,[1024,256],True),
              (Q-1024,[512,512],True),(Q-1024,[0,0],True),(Q-16,[8,8],True),(Q-16,[0,0],True)]
    out={}
    for e in ('58','46','42'):
        p=packet[e]; row=p['row']; roots,owners,head=(row[k] for k in ('roots','owners','head'))
        rows=[(7,18),(L['Q7'],int(e))];cs=C.State(rows); reg=PrimeRegistry(p['ecpp']);used=set()
        def prime(q):
            if q>=2**64:used.add(q)
            return reg(q)
        C.validate_forest(cs,roots,owners,head,prime)
        a=C.Forest(cs,roots,owners,head).lower()[0]
        req(a==exact_absence_bound(rows,roots,owners,head,(19,),B) and used==reg.subjects,'independent same-forest mismatch')
        s=State(rows,row,prime,[],[7,L['Q7']],3);req(s.D==cs.D and s.X==cs.X and s.bad==(19,),'weighted state mismatch')
        values=[]
        for th,w,par in expected:
            values.append(Dual(s,th,w,0,[0]*len(s.mult),par,False,par).lower())
        req([[t,w,b,v] for (t,w,b),v in zip(expected,values)]==p['scores'],'price witness differs')
        al,ah=logn(a);req(Q*al-10**12<=values[0]<=Q*ah,'zero-price control drift')
        best=max(v for v in values if v is not None)
        req(a<B and best<Q*logn(B)[0] and values[2] is None,'unexpected budget or closure')
        out[e]={'floor':len(str(a))-1,'roots':len(roots),'owners':len(owners),'ecpp':len(used),
                'log10_forest_gain_millionths':interval(best-Q*ah,best-Q*al),
                'paired_flow_gain_millionths':[interval(values[i]-values[i+1],values[i]-values[i+1]) for i in (3,5)],
                'log10_gap_to_cap_millionths':interval(Q*logn(B)[0]-best,Q*logn(B)[1]-best)}
        s.options.cache_clear();s.tail_info.cache_clear();Dual.node.cache_clear()
    return {'key':[7,18],'direct':len(whole),'remaining':residual,'comparisons':out,'new_complete':[],'key_closed':False,'shards_claimed':0}

if __name__=='__main__':
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=replay(json.loads((H/'Forests.json').read_bytes()));req(r==json.loads((H/'Receipt.json').read_bytes()),'pinned receipt differs');print(json.dumps(r,indent=2))
