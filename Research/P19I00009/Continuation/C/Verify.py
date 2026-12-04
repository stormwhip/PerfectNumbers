"""Offline continuation binder for exact f18 deltas. The historical entry is not run."""
from argparse import ArgumentParser
from math import prod
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Axis import exact,axis
from Multi import mixed,P28,HINTS28
from Scope import EXPECTED,scope,init,SIG,prime,P26,T,S

P18=14863990260970928454597793518456513408240824053498335813959323819651
P20=2233708923792387433596542527687
P22=345187481138292622844800886903949717095755146452651593639933
P24=4352213479400770817909729422844732897758883974637251
AXES={18:(P18,[2,4,6],14),20:(P20,[2,4,6,8,10,12],28),
      22:(P22,[1,2,4,5,6],15),24:(P24,[2,4,6],16),
      26:(P26,[1,2,4,5,6,8],18),28:(P28,[1,2,4],10)}
HINTS={18:{2:(3067,6277,277863066643770241),6:(20662699,28722459221)},20:{2:(1052413,)},
       24:{2:(6408998594096143,53841033139765574887,4031492972222007614534827,250880601818897969368480650056057187823)},
       22:{1:(5051,123840295597793,199654760500427),4:(3391,15101,3027901,41452685371,2558340875195574031)},
       28:HINTS28}


def verify(requested):
    assert __debug__ and set(requested)<=set(AXES)
    init()
    whole=[]; fibers=[]
    for h in sorted(set(requested)):
        root=exact(h)
        assert root['scope']==[18,h] and root['rows']==[[p,e] for p,e in scope(h).items()]
        cell={'scope':[18,h],'root':root,'whole':root['closed']}
        if h in AXES and not root['closed']:
            p,expect,tail=AXES[h]; hh,tt=axis(h,p)
            assert (hh,tt)==(expect,tail)
            cell.update(owner=str(p),axis=hh,tail=tt,cuts=[],remaining=[])
            for e in hh:
                z=HINTS.get(h,{}).get(e,())
                assert all(prime(y) and SIG(p,e)%y==0 for y in z)
                if (h,e)==(24,2):
                    assert all(prime(y) for y in (3,79,229)) and prod(z)*3*79*229==SIG(p,e)
                a=exact(h,((p,e),),z)
                assert a['scope']==[18,h,p,e] and a['rows']==[[q,v] for q,v in (scope(h)|{p:e}).items()]
                if not a['closed'] and (h>=22 or (h,e) in {(18,4),(20,10)}):
                    receivers=(T,S) if (h,e)==(20,10) else None
                    m=mixed(h,scope(h)|{p:e},z,receivers=receivers)
                    assert m['scope']==[18,h,p,e] and m['rows']==[(q,v) for q,v in (scope(h)|{p:e}).items()]
                    mode='two_target_matrix' if receivers else 'three_target'
                    a={'two_target':a,mode:m,'closed':m['closed'],'scope':m['scope']}
                cell['cuts'].append(a)
                if not a['closed']:cell['remaining'].append(e)
            cell['whole']=not cell['remaining']
        if cell['whole']:whole.append([18,h])
        fibers.append(cell)
    still=[[18,h] for h in EXPECTED if [18,h] not in whole]
    return {'schema':'P19I00009-F18-Continuation-1','key':[19,30],
            'frontier_before': [[18,h] for h in EXPECTED], 'closed_cells':whole,
            'frontier_after':still,'fibers':fibers}


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('heights',type=int,nargs='*')
    a.add_argument('--check',action='store_true')
    args=a.parse_args(); heights=args.heights or sorted(AXES)
    result=json.loads(json.dumps(verify(heights)))
    if args.check:
        receipt=json.loads((HERE/'Receipt.json').read_bytes())
        assert receipt['schema']==result['schema'] and result['key']==receipt['key']
        assert receipt['frontier_before']==result['frontier_before']
        assert result['fibers']==[z for z in receipt['fibers'] if z['scope'][1] in heights]
        assert result['closed_cells']==[z for z in receipt['closed_cells'] if z[1] in heights]
        assert result['frontier_after']==[z for z in receipt['frontier_before'] if z not in result['closed_cells']]
    print(json.dumps(result,indent=2))
