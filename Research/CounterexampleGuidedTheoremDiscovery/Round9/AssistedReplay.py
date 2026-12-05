"""Cold compose Round 9 assisted packets; never part of the autonomous run input."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round6'))
from AssistedUnion import compose_assisted, evidence, invoke

SCOPES={2,18,22,36}


def forest_packet(path):
    receipt=invoke(HERE.parent/'Round7'/'AutoAbsence.py',path.resolve())
    if receipt['key']!=[7,24] or receipt['first'] not in SCOPES:
        raise ValueError('unexpected assisted scope')
    return receipt


def frozen_packets():
    return [HERE.parent/'Round6'/'F36Upper.json',
            *(HERE/(n+'.json') for n in ('AssistTwoStandard','AssistEighteenMaskPacket',
              'AssistEighteenTwoPacket','AssistEighteenNearPacket','AssistThirtySixDirect',
              'AssistThirtySixLower','AssistThirtySixFinal','AssistTwentyTwoPacket',
              'AssistTwentyTwoSupplementPacket'))]


def high_eighteen():
    r=invoke(HERE/'AssistEighteenHighReplay.py',HERE/'AssistEighteenHighPacket.json')
    if r['key']!=[7,24] or r['first']!=18 or not r['g16_complete']:
        raise ValueError('wrong f18 high replay scope')
    return r


def run(packets, workers=1, *, round9=False, extra=()):
    baseline, proofs=evidence(workers)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        additions=list(pool.map(forest_packet,packets))
    if round9:
        additions.append(high_eighteen())
        for name in ('AssistTwoResidualPacket','AssistTwoG12FullPacket','AssistTwoG2Packet','AssistTwoDeepPacket',
                     'AssistTwoDeepSupplementPacket'):
            r=invoke(HERE/'AssistTwoReplay.py',HERE/(name+'.json'))
            if r['key']!=[7,24] or r['first']!=2:
                raise ValueError('wrong low-two replay scope')
            additions.append(r)
    additions.extend(extra)
    result=compose_assisted(baseline,[*proofs,*additions])
    return {**result,'new_packets':[{k:r[k] for k in ('first','sha256','new_complete')} for r in additions]}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet',nargs='*',type=Path)
    p.add_argument('--require-key',action='store_true')
    p.add_argument('--round9',action='store_true',help='include frozen Round 9 assisted packets')
    p.add_argument('--workers',type=int,default=4,choices=range(1,9))
    a=p.parse_args()
    result=run([*(frozen_packets() if a.round9 else []),*a.packet],a.workers,round9=a.round9)
    if a.require_key and not result['canonical_key_proved']:
        raise SystemExit(f"canonical key still open at {result['remaining']}")
    print(json.dumps(result,indent=2))
