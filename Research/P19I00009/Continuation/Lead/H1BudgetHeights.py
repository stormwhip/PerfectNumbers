"""Rebuild full mandatory-five covers on selected lower positive-three layers."""
from pathlib import Path
import argparse
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Budget48 import E, abundance_joint
from H1Ordinary5 import run as mandatory_five

FACTORS={6:(1093,),12:(797161,),16:(1871,34511),18:(1597,363889),30:(683,102673,4404047),
         36:(13097927,17189128703),42:(431,380808546861411923),46:(1223,21997,5112661,96656723)}
CUTOFF={h:1103 for h in FACTORS}
EXPECTED={42:(169,1338,2407),46:(169,1332,2416)}
H36_OPEN=[6,10,12,16,22,30,36,40,42,46,48,52,58,60,70,72,76,78,82]
H30_OPEN=[6,10,12,16,18,22,30,36,40,42,46,48,52,58,60,66,70,72,76,78,82,88,90,96,100,102,
          106,108,118,126,130,138,142]
H16_OPEN=[6,10,12,16,18,22,30,36,40,42,46,48,52,58,60,66,70,72,76,78,82,88,90,96,100,102,
          106,108,112,118,120,126,130,136,138,142,148,150,156,160,162,166,168,172,178,180,186,
          190,192,196,198,210,216,220,222,226,228,232,238,250,252,256,262,270,276]
H18_OPEN=[6,10,12,16,18,22,30,36,40,42,46,48,52,58,60,66,70,72,76,78,82,88,90,96,100,102,
          106,108,112,118,120,126,130,136,138,142,148,150,156,160,162,166,168,172,178,180,186,
          190,192,196,198,210,216,220,222,226,228,232,238,250,252,256,258,262,270,276,280]


def prove(h, cut=None):
    assert __debug__ and h in FACTORS
    E.FACTORS[h]=FACTORS[h]
    (axis,)=mandatory_five((h,))
    assert axis['scope']==[18,1,h] and axis['owner']==5
    cutoff=CUTOFF[h] if cut is None else cut
    out=E.run(h,axis['open'],cutoff=cutoff,combine=abundance_joint)
    assert out['scope']==axis['scope'] and [r['v5'] for r in out['results']]==axis['open']
    rem=[r['v5'] for r in out['results'] if not r['closed']]
    first=min((r['lower_floor'] for r in out['results'] if 'lower_floor' in r),default=None)
    return dict(scope=axis['scope'],axis_size=len(axis['open']),tail=axis['tail'],cutoff=cutoff,
                lower_floor=first,remaining=rem,closed=not rem)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('h',type=int,nargs='+')
    p.add_argument('--cutoff',type=int);p.add_argument('--check',action='store_true')
    a=p.parse_args()
    out=[prove(h,a.cutoff) for h in a.h]
    if a.check:
        assert a.cutoff is None and len(set(a.h))==len(a.h) and set(a.h)<={16,18,30,36,*EXPECTED}
        for h,row in zip(a.h,out):
            if h==16:
                assert not row['closed'] and row['remaining']==H16_OPEN
                assert (row['axis_size'],row['tail'],row['lower_floor'])==(174,1372,2213)
            elif h==18:
                assert not row['closed'] and row['remaining']==H18_OPEN
                assert (row['axis_size'],row['tail'],row['lower_floor'])==(174,1370,2205)
            elif h==30:
                assert not row['closed'] and row['remaining']==H30_OPEN
                assert row['axis_size']==172 and row['lower_floor']==2305
            elif h==36:
                assert not row['closed'] and row['remaining']==H36_OPEN
                assert (row['axis_size'],row['tail'],row['lower_floor'])==(172,1350,2341)
            else:
                assert row['closed'] and not row['remaining']
                assert (row['axis_size'],row['tail'],row['lower_floor'])==EXPECTED[h]
    print(json.dumps(out,sort_keys=True,separators=(',',':')))
