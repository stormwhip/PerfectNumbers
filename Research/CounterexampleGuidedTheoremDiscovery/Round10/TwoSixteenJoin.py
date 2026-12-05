"""Cold union of the g16-only matching-axis proof fragments; fail on any gap."""
import json
from pathlib import Path
import sys
from time import perf_counter
HERE=Path(__file__).resolve().parent; R=HERE.parent
sys.path.insert(0,str(R/'Round6'))
from LowTwo import verify

ROSTER=(('Round9','AssistTwoResidualPacket.json'),('Round9','AssistTwoDeepPacket.json'),
        ('Round9','AssistTwoDeepSupplementPacket.json'),('Round10','TwoSixteenPacket.json'),
        ('Round10','TwoSixteenSupplementPacket.json'))

def gaps(nodes,path=()):
    if any(x['closed'] for x in nodes):return []
    axes=[x for x in nodes if 'pivot'in x]
    if not axes:return [list(path)]
    scope=lambda x:(x['pivot'],x['bare_tail'],x['original_domain'],x['narrowed_domain'],x['bans'])
    if any(scope(x)!=scope(axes[0]) for x in axes):raise ValueError('incompatible axes')
    n=axes[0]; out=[]
    for h in n['narrowed_domain']:
        kid=[x['closed_children'][str(h)] for x in axes if str(h) in x['closed_children']]
        out+=gaps(kid,path+((n['pivot'],h),))
    return out

def main():
    if not __debug__:raise ValueError('assertions required')
    t=perf_counter(); data=[]
    for d,f in ROSTER:
        r=verify(R/d/f); assert r['key']==[7,24] and r['first']==2;data.append(r);print(f,'cold',round(perf_counter()-t,3),file=sys.stderr,flush=True)
    left=gaps([u['cases']['16'] for u in data]);
    if left:raise ValueError(f'g16 still open: {left}')
    print(json.dumps({'key':[7,24],'first':2,'second':16,'whole_second':True,'whole_first':False,'key_claimed':False,'open_paths':[],
                      'sources':[{'path':f'{d}/{f}','sha256':r['sha256']} for (d,f),r in zip(ROSTER,data)],'seconds':round(perf_counter()-t,3)},indent=2))
if __name__=='__main__':main()
