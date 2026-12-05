"""Cold authenticated Round 10 assisted composition; not autonomous input."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R9=HERE.parent/'Round9'
sys.path.insert(0,str(R9))
from AssistedReplay import frozen_packets,invoke,run


def eighteen_ten():
    r=invoke(HERE/'EighteenTenReplay.py')
    a=invoke(R9/'AssistEighteenG10.py')
    if (r['key'],r['first'],r['second'],r['whole_second_closed'],r['remaining'])!=([7,24],18,10,True,[]):
        raise ValueError('incomplete f18 g10 receipt')
    sys.path.insert(0,str(HERE.parent/'Round7'))
    from AutoAbsence import Q,child_domain
    p=a['scope'][-1][0]
    d,tail=child_domain([(7,24),(Q,18)],(19,),p)
    if d['10']!=[tuple(x) for x in a['scope']] or tail!=a['second_bare_tail']:
        raise ValueError('wrong outer f18 domain')
    return {'key':[7,24],'first':18,'sha256':r['sha256'],'new_complete':[],
            'proof':{'pivot':p,'domain':list(map(int,d)),'tail':tail,
                     'cases':{'10':{'strict_arithmetic':True}}}}


def eighteen_six():
    r=invoke(HERE/'EighteenSixReturn.py')
    if (r['key'],r['first'],r['second'])!=([7,24],18,6):
        raise ValueError('wrong f18 g6 receipt')
    d=set(map(str,r['third_domain']))
    if set(r['closed'])&set(r['open']) or set(r['closed'])|set(r['open'])!=d:
        raise ValueError('incomplete third-height partition')
    child={'pivot':r['third_pivot'],'domain':r['third_domain'],'tail':r['third_tail'],
           'cases':{k:{'strict_arithmetic':True} for k in r['closed']}}
    return {'key':[7,24],'first':18,'sha256':'round10-eighteen-six-return','new_complete':[],
            'proof':{'pivot':r['pivot'],'domain':r['domain'],'tail':r['tail'],'cases':{'6':child}}}


def low_two(path):
    return invoke(R9/'AssistTwoReplay.py',path)


def replay(low,workers):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        future=pool.submit(eighteen_ten)
        other=pool.submit(eighteen_six)
        rs=list(pool.map(low_two,low))
        r=invoke(HERE/'EighteenTwelveReplay.py',HERE/'EighteenTwelveCompletePacket.json')
        if r['key']!=[7,24] or r['first']!=18 or not r['g12_complete']:
            raise ValueError('incomplete f18 g12 receipt')
        s=invoke(HERE/'EighteenSixReplay.py',HERE/'EighteenSixBoundedPacket.json')
        if s['key']!=[7,24] or s['first']!=18:
            raise ValueError('wrong f18 g6 forest receipt')
        rs.extend((future.result(),other.result(),r,s))
    return run(frozen_packets(),workers,round9=True,extra=rs)


def frozen_low():
    return [HERE/(name+'.json') for name in ('TwoSixteenPacket','TwoSixteenSupplementPacket',
            'TwoTwentyEightPacket','TwoTwentyEightMidPacket','TwoTwentyEightLastPacket',
            'TwoEulerPacket','TwoEulerNestedPacket','TwoEulerMidPacket','TwoEulerDeltaPacket',
            'TwoEighteenEndPacket',
            *(f'TwoEulerExtraH{h}{s}Packet' for h in (28,40) for s in ('Screen','Extra','K4')))]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('low',type=Path,nargs='*')
    p.add_argument('--workers',type=int,default=4,choices=range(1,9))
    p.add_argument('--require-key',action='store_true')
    a=p.parse_args()
    r=replay([*frozen_low(),*a.low],a.workers)
    if a.require_key and not r['canonical_key_proved']:
        raise SystemExit(f"canonical key still open at {r['remaining']}")
    print(json.dumps(r,indent=2))
