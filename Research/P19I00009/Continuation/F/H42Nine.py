"""Cold proof of full h42 L=9 nested partition."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Fixed import split,price,P


def check():
    assert __debug__
    a=split(9);sp,done,stay=a
    assert sp['spectrum']==list(range(2,43,2)) and sp['first_unaffordable']==85
    assert done=={**dict.fromkeys(range(2,39,6),'abundance'),42:'mandatory_owner_no_height'}
    floors={}
    for h in stay:
        q=price(a,9,h);assert q['closed'];print(json.dumps(q),flush=True)
        if q['why']=='fixed_euler':assert q['floor']>=2400;floors[h]=q['floor']
        else:assert q['why']=='odd';floors[h]='odd'
    assert floors[4]==2487 and floors[6]==2406 and sorted([*floors,*done])==sp['spectrum']
    return dict(scope=[12,42,P,9],split=sp,cheap_closed=done,bank=floors,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check']
    print(json.dumps(check()),flush=True)
