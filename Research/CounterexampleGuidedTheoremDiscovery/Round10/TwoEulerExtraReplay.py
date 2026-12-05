"""Cold recheck and union on assigned disjoint exact Euler branches only."""
import json,sys
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'Round6'))
from LowTwo import verify


def join(parts):
    a=parts[0]
    if any('pivot' not in x and x['closed'] for x in parts):
        assert len(parts)==1,'overlapping complete leaf'
        return {'closed':True}
    sig=lambda x:(x['pivot'],x['bare_tail'],x['original_domain'],x['narrowed_domain'],x['absence_closed'])
    assert all(sig(x)==sig(a) for x in parts),'exact axis mismatch'
    residual=[]; refinements={}
    for k in a['narrowed_domain']:
        nodes=[x['closed_children'][str(k)] for x in parts if str(k) in x['closed_children']]
        if not nodes:residual.append(k);continue
        if all(n.get('local',{}).get('reason') and not 'pivot' in n for n in nodes):
            assert all(n==nodes[0] for n in nodes);continue
        r=join(nodes)
        if not r['closed']:
            residual.append(k)
            refinements[str(k)]=r
    return {'closed':not residual,'pivot':a['pivot'],'width':len(a['narrowed_domain']),
        'tail':a['bare_tail'],'remaining':residual,'refinements':refinements}


def replay(paths):
    assert __debug__
    by={'28':[],'40':[]}; hashes={}
    for p in paths:
        r=verify(p); assert r['key']==[7,24] and r['first']==2 and not r['new_closed']
        g=r['cases']['1']; assert (g['pivot'],g['bare_tail'],len(g['narrowed_domain']))==(18041773231,225,56)
        # LowTwo regenerates inherited arithmetic-only siblings without packet input.
        cc={h:n for h,n in g['closed_children'].items() if not n.get('local',{}).get('reason')}
        assert cc and cc.keys()<=by.keys()
        for h,n in cc.items():
            assert (n['pivot'],n['bare_tail'],len(n['narrowed_domain']))==(563514557,199 if h=='28' else 171,43 if h=='28' else 37)
            by[h].append(n)
        assert r['sha256'] not in hashes.values();hashes[p.name]=r['sha256']
    return {'key':[7,24],'first':2,'g':1,'axis':18041773231,
        'reports':{h:join(v) for h,v in by.items() if v},'hashes':hashes,
        'first_closed':False,'key_closed':False,'shards_claimed':0}


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    default=[p for h in ('28','40') for suffix in ('Screen','Extra','K4','K4Last') if (p:=H/f'TwoEulerExtraH{h}{suffix}Packet.json').exists()]
    print(json.dumps(replay([Path(x) for x in sys.argv[1:]] or default),indent=2))
