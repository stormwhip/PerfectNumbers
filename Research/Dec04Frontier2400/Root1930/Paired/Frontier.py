"""Cold aggregation of direct original-seed certificates with disjoint frozen 118-cell complement."""
from pathlib import Path
import json,subprocess,sys
D=Path(__file__).resolve().parent; H=D.parent

def run(script,*args):
    res=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(script),*args],stdout=subprocess.PIPE,text=True,check=True)
    return json.loads(res.stdout.splitlines()[-1])
def verify(legacy=False):
    assert __debug__
    base=run(H/'Replay.py','--verify-historical-firsts');old={int(f):hs for f,hs in base['open_seconds'].items()};assert base['remaining']==118 and old[2]==[1,2,4,6,10] and base['historical_first_open']==[1,2,12,18]
    fresh=set();details={}
    for h,script in [(1,'H1Check.py'),(2,'GridCheck.py'),(10,'Check.py')]+([] if legacy else [(4,'Complete4.py')]):
        obj=run(D/script); assert obj['key']==[19,30] and obj['open']==0
        if h==1:assert (obj['f'],obj['h'],obj['kind'])==(2,1,'EXACT_SECOND') and obj['closed']==1093
        if h==2:assert (obj['f'],obj['h'],obj['kind'],obj['status'])==(2,2,'EXACT_SECOND','PROVED') and obj['closed']==7111
        if h==4:assert (obj['f'],obj['h'],obj['kind'],obj['status'],obj['resolved_pairs'])==(2,4,'EXACT_SECOND','PROVED',21)
        if h==10:assert (obj['first'],obj['second'],obj['kind'],obj['status'])==(2,10,'EXACT_SECOND','PROVED') and obj['closed_pivot_exponents']==list(range(2,33,2))
        assert h in old[2] and h not in fresh;fresh.add(h);details[h]=obj['sha256']
    remain={f:[h for h in heights if (f,h) not in {(2,x) for x in fresh}] for f,heights in old.items()};count=115 if legacy else 114;assert remain[2]==([4,6] if legacy else [6]) and sum(map(len,remain.values()))==count
    print(json.dumps(dict(key=[19,30],status='OPEN',baseline_count=118,firsts_remaining=[f for f,hs in remain.items() if hs],new_seconds=[[2,h] for h in sorted(fresh)],tree_sha256=details,open_seconds=remain,remaining=count,scope='A only; other disjoint agents excluded'),sort_keys=True))
if __name__=='__main__':
    assert sys.argv[1:] in ([],['--legacy']);verify(sys.argv[1:]==['--legacy'])
