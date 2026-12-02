"""Plan exact inherited Q572 A-cofactor and roughness intervals; no new cutoff claim."""
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cofactor import F,H,need,windows
from SpeedJoin import PLAN

PIN='75b6bef03e46ccee45c5a778ac907a01054bee28127f15c928026342fa2b3916'
KEYS=((269,11,2),(269,17,2))

def pieces(lo,hi,a,b):
    """Disjoint complement of intersection with already completely covered [a,b]."""
    if lo>hi:return []
    if max(lo,a)>min(hi,b):return [(lo,hi)]
    return [span for span in ((lo,a-1),(b+1,hi)) if span[0]<=span[1]]


def plan_571(p=H/'Budget75Q572.json'):
    data=p.read_bytes().replace(b'\r\n',b'\n')
    need(sha256(data).hexdigest()==PIN,'stale or unknown base receipt')
    old=json.loads(data); oldR=old['R']; R=13*10**12; Q=10**571; K=10**75
    need(F.R==old['base_roughness'] and int(old['Q'])==10**572 and int(old['K'])==K and oldR<=R,'incompatible roughness or threshold scope')
    need(old['rough_trial_counts']==[1013173907] and all(row['result']['excluded'] is True for row in old['tests']),'base not a complete A-only replay')
    need(not any(key[0]==103 for key in windows(K,Q)),'new C source obligations require proof')
    try:
        F.R=R; windows.cache_clear(); new=windows(K*old['base_roughness']//R,Q)
    finally:
        F.R=old['base_roughness']; windows.cache_clear()
    tests={tuple(row['key']):row for row in old['tests']}; pending=[]
    for key in KEYS:
        row=tests[key];_,c,a=key; g,e=PLAN[c]; result=row['result']
        need(row['power']==a and row['upper']==row['U'] and row['lower']==oldR,'base direction is not the complete cofactor window')
        need(result['groups']==g and result['extra']==e,'changed residue plan')
        low,high=R,new[key];base_lo,base_hi=row['lower'],row['upper']
        missing=pieces(low,high,base_lo,base_hi)
        pending.append(dict(key=key,required=(low,high),inherited=(max(low,base_lo),min(high,base_hi)),pending=missing))
    return dict(base=PIN,base_R=oldR,R=R,Q=str(Q),rough_extension=[oldR,R-1],new_window_count=len(new),windows=pending,
                status='PLAN ONLY; inherits named checked intervals, not the old endpoint; rough and CRT tails not proved')

if __name__=='__main__':print(json.dumps(plan_571(),indent=1))
