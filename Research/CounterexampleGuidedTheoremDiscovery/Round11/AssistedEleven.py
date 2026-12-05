"""Cold replay Round 11 increments against the frozen Round 10 evidence, never autonomous input."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R10=HERE.parent/'Round10'
sys.path.insert(0,str(R10))
from AssistedTen import eighteen_ten,eighteen_six,frozen_low,frozen_packets,invoke,low_two,run


def checked_g6(path):
    r=invoke(R10/'EighteenSixReplay.py',path)
    if r['key']!=[7,24] or r['first']!=18:
        raise ValueError('foreign g6 scope')
    return r


def eighteen_twelve():
    r=invoke(R10/'EighteenTwelveReplay.py',R10/'EighteenTwelveCompletePacket.json')
    if r['key']!=[7,24] or r['first']!=18 or not r['g12_complete']:
        raise ValueError('incomplete f18 g12 receipt')
    return r


def narrow_six(path):
    r=invoke(HERE/'SixNestedReplay.py',path)
    if (r['key'],r['first'],r['second'])!=([7,24],18,6):
        raise ValueError('wrong nested g6 receipt')
    return {'key':r['key'],'first':18,'new_complete':[],'sha256':r['patch']['sha256'],
            'proof':r['patch']['proof']}


def twenty_eight():
    r=invoke(HERE/'EighteenTwentyEightReplay.py')
    if r['scope']!=[7,24,2,18,28] or r['remaining'] or not r['whole_third_closed']:
        raise ValueError('incomplete g18 h28')
    # Recompute exact outer axes; the specialized verifier already discharges h28.
    sys.path.insert(0,str(R10.parent/'Round6'))
    from LowTwo import P,inventory,derive,child_domain,C
    _,d,tail=inventory(); rows=d['18']; q=58395133; b,_=derive(rows)
    if b!=(19,) or not C.pc.prime64(q) or C.State(rows).D%q:
        raise ValueError('wrong f2 g18 anchor')
    ds,t=child_domain(rows,b,q)
    if '28' not in ds:
        raise ValueError('missing authenticated h28')
    return {'key':[7,24],'first':2,'new_complete':[],'sha256':r['sha256'],
            'proof':{'pivot':P,'domain':list(map(int,d)),'tail':tail,'cases':{'18':{
                'pivot':q,'domain':list(map(int,ds)),'tail':t,'cases':{'28':{'strict_arithmetic':True}}}}}}


def frozen_low_eleven():
    return [HERE/(n+'.json') for n in ('EulerNarrowFirstPacket','EulerNarrowSixPacket',
        'EulerNarrowTenPacket','EulerFortyTwoPacket','EighteenNarrowH2Packet','EighteenNarrowH16Packet',
        'EighteenNarrowH22Packet','EulerExtraH40K2L0P61971197179Packet',
        'EulerExtraH40K4L6P61586003060665464734207Packet','EulerExtraH40K6L0P23826177541587097412153696419Packet',
        'EulerExtraH40K12L0P66041Packet','EulerExtraH40K18L0P2551Packet','EulerExtraH40K28L0P0Packet',
        'EulerLastTwoPacket','EulerNarrowFifthPacket','EulerNarrowSixthPacket',
        *(f'EulerExtraH28K{s}Packet' for s in ('12L0P8665897Extra','12L0P8665897Last','12L0P8665897Partial',
              '18L0P8665897Extra','18L0P8665897Final','18L0P8665897Last','18L0P8665897Partial',
              '22L0P0','28L0P226214462173211125383491','2L0P61971197179','40L0P0',
              '4L6P61586003060665464734207','6L0P23826177541587097412153696419')))]


def forty_six():
    r=invoke(HERE/'SixFortySixReplay.py')
    if r['scope']!=[7,24,18,6,46] or r['remaining'] or not r['whole_third_closed']:
        raise ValueError('incomplete g6 h46')
    a=invoke(R10/'EighteenSixReturn.py')
    if (a['key'],a['first'],a['second'])!=([7,24],18,6) or 46 not in a['third_domain']:
        raise ValueError('wrong canonical f18 g6 h46 anchor')
    node={'pivot':a['third_pivot'],'domain':a['third_domain'],'tail':a['third_tail'],
          'cases':{'46':{'strict_arithmetic':True}}}
    return {'key':[7,24],'first':18,'sha256':r['sha256'],'new_complete':[],
            'proof':{'pivot':a['pivot'],'domain':a['domain'],'tail':a['tail'],'cases':{'6':node}}}


def last_nested(path):
    r=invoke(HERE/'SixLastNestedReplay.py',path)
    if (r['key'],r['first'],r['second'])!=([7,24],18,6):
        raise ValueError('wrong final nested scope')
    return {'key':r['key'],'first':18,'new_complete':[],'sha256':r['patch_sha256'],'proof':r['proof']}


def h2_six(path):
    r=invoke(HERE/'SixLastUnsplitReplay.py',path)
    if r['key']!=[7,24] or r['first']!=18:
        raise ValueError('foreign h2 scope')
    return r


def compose(low, six, workers, h2=(), nested=()):
    specs=[(eighteen_ten,()),(eighteen_six,()),(eighteen_twelve,()),(twenty_eight,()),(forty_six,()),
           *((low_two,(p,)) for p in [*frozen_low(),*frozen_low_eleven(),*low]),
           *((checked_g6,(p,)) for p in [R10/'EighteenSixBoundedPacket.json',HERE/'SixUnsplitSixtyPacket.json',
                 HERE/'SixLastUnsplitSeventyTwoPacket.json',*six]),
           *((narrow_six,(HERE/(n+'.json'),)) for n in ('SixNestedBoundedPacket',
                 'SixLastLowK10P239806860154151772632052523923304768946478722280351793Packet',
                 'SixLastLowK12P903064033ScreenPacket','SixLastLowK12P903064033LastDonorPacket')),
           *((h2_six,(p,)) for p in [HERE/'SixLastUnsplitTwoCompletePacket.json',*h2]),
           *((last_nested,(p,)) for p in [HERE/'SixLastNestedFinalPacket.json',*nested])]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        additions=list(pool.map(lambda s:s[0](*s[1]),specs))
    return run(frozen_packets(),workers,round9=True,extra=additions)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--low',nargs='*',type=Path,default=[])
    p.add_argument('--six',nargs='*',type=Path,default=[])
    p.add_argument('--workers',type=int,default=6,choices=range(1,9))
    p.add_argument('--require-key',action='store_true')
    p.add_argument('--h2',nargs='*',type=Path,default=[])
    p.add_argument('--nested',nargs='*',type=Path,default=[])
    a=p.parse_args(); result=compose(a.low,a.six,a.workers,a.h2,a.nested)
    if a.require_key and not result['canonical_key_proved']:
        raise SystemExit(f"canonical key still open at {result['remaining']}")
    print(json.dumps(result,indent=2))
