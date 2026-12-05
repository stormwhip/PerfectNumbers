"""Cold mixed exact arithmetic + forest replay for the whole f18:g10 fibre."""
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from EighteenTen import AXES,B,BAD,NEW_OUTPUTS,PIVOT,C,dive,old_scope,require,sigma,state
from AutoAbsence import PrimeRegistry,child_domain,exact_absence_bound,unique


def replay(path):
    require(__debug__,'do not use -O')
    sys.set_int_max_str_digits(0)
    raw=path.read_bytes(); pkt=json.loads(raw,object_pairs_hook=unique)
    require(set(pkt)=={'key','first','second','pivot','forests','ecpp'} and pkt['key']==[7,24]
            and pkt['first']==18 and pkt['second']==10 and pkt['pivot']==PIVOT,'wrong scope')
    prefix=old_scope()['scope']  # independently authenticates exact ban 3 and parent prefix
    require(C.pc.prime64(PIVOT) and sigma(*prefix[-1])%PIVOT==0,'unforced pivot')
    original,bare=child_domain(prefix,(19,),PIVOT)
    live,tail=child_domain(prefix,BAD,PIVOT)
    require(live.keys()<=original.keys() and bare==tail==90,'incomplete baseline comparison')
    require(type(pkt['forests']) is dict and pkt['forests'].keys()==live.keys()-{'40'},'wrong forest coverage')
    require(type(pkt['ecpp']) is dict,'bad ECPP table')
    ecpp=pkt['ecpp'];used=set()
    @cache
    def prime(p):
        if p<2**64:
            return C.pc.prime64(p)
        z=str(p);used.add(z)
        return z in ecpp and PrimeRegistry({z:ecpp[z]})(p)
    floors={}
    for a,f in pkt['forests'].items():
        require(type(f) is dict and set(f)=={'roots','owners','head'},'bad forest')
        rr=live[a]; st=C.State(rr,absent=(3,))
        require(not st.conflict and st.bad==BAD,'wrong masked state')
        roots,owners,head=(f[k] for k in ('roots','owners','head'))
        require(type(roots) is list and all(type(p) is int and p>2 for p in roots)
                and type(owners) is list and all(type(e) is list and len(e)==2 and
                   all(type(p) is int and p>2 for p in e) for e in owners)
                and type(head) is int and 1<=head<=1024,'malformed forest labels')
        C.validate_forest(st,roots,owners,head,prime)
        lo=C.Forest(st,roots,owners,head).lower()[0]
        independent=exact_absence_bound(rr,roots,owners,head,BAD,B)
        require(lo==independent and lo>B,'not strict in both exact implementations')
        floors[a]=len(str(lo))-1
    require(set(ecpp)==used,'unused ECPP subjects')
    rr=tuple(live['40']); st=state(rr); steps=[0]
    more=tuple(sorted(NEW_OUTPUTS[41],reverse=True))+AXES[1:]
    require(st is not None and len(more)==len(set(more)) and
            all(C.pc.prime64(p) and st[1]%p==0 for p in more),'bad arithmetic receivers')
    require(dive(rr,st,more,8000,steps) is False,'arithmetic leaf not excluded')
    return {'key':[7,24],'first':18,'second':10,'pivot':PIVOT,'baseline_domain':list(map(int,original)),
            'ban_closed':sorted(map(int,original.keys()-live.keys())),'bare_tail':tail,
            'arithmetic_closed':[40],'arithmetic_checked':steps[0],'forest_floors':floors,
            'ecpp_subjects':len(used),'remaining':[],'whole_second_closed':True,
            'whole_first_closed':False,'sha256':sha256(raw).hexdigest()}


if __name__=='__main__':
    args=sys.argv[1:]
    require(len(args)<=1,'usage: EighteenTenReplay.py [packet]')
    print(json.dumps(replay(Path(args[0]) if args else HERE/'EighteenTenPacket.json'),indent=2))
