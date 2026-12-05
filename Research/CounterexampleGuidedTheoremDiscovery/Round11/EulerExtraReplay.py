"""Cold composition of authorized exact h=28 and h=40 residual proofs."""
import json,sys
from pathlib import Path
H=Path(__file__).resolve().parent; OLD=H.parent/'Round10'
sys.path.insert(0,str(OLD))
from TwoEulerExtraReplay import join,verify


def replay(paths):
    assert __debug__
    by={'28':[],'40':[]}; hashes={}
    def genuine(x):return not x.get('local',{}).get('reason')
    for p in paths:
        r=verify(p); assert r['key']==[7,24] and r['first']==2 and not r['new_closed']
        g=r['cases']['1']; assert (g['pivot'],g['bare_tail'],len(g['narrowed_domain']))==(18041773231,225,56)
        cc={h:n for h,n in g['closed_children'].items() if genuine(n)}
        assert cc and cc.keys()<=by.keys()
        for h,n in cc.items():
            assert (n['pivot'],n['bare_tail'],len(n['narrowed_domain']))==(563514557,199 if h=='28' else 171,43 if h=='28' else 37)
            by[h].append(n)
        assert p.name not in hashes and r['sha256'] not in hashes.values();hashes[p.name]=r['sha256']
    closed={h:join(v) for h,v in by.items() if v}
    return {'key':[7,24],'first':2,'g':1,'axis':18041773231,'reports':closed,
            'third_closed':[int(h) for h,v in closed.items() if v['closed']], 'hashes':hashes,
            'first_closed':False,'key_closed':False,'shards_claimed':0}


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    known=[OLD/f'TwoEulerExtraH{h}{s}Packet.json' for h in ('28','40') for s in ('Screen','Extra','K4')]
    default=known+sorted(H.glob('EulerExtraH*Packet.json'))
    print(json.dumps(replay([Path(x) for x in sys.argv[1:]] or default),indent=2))
