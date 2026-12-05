"""Cold-replay the fixed f22 packet roster; reject incomplete scope."""
import json
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path.insert(0,str(R/'Round4'))
from JoinSeven import coverage,invoke

ROSTER=(('Round3','SevenF22.json'),('Round4','MidSevenNestedPacket.json'),
        ('Round5','F22Packet.json'),('Round6','F22OtherPacket.json'),
        ('Round6','F22OtherSplitPacket.json'),('Round9','AssistTwentyTwoPacket.json'),
        ('Round9','AssistTwentyTwoSupplementPacket.json'))


def main():
    sys.set_int_max_str_digits(0)
    t=perf_counter(); proof=R/'Round3'/'SevenReplay.py'; receipts=[]
    for folder,name in ROSTER:
        r=invoke(proof,R/folder/name)
        if r['first']!=22:raise ValueError('wrong first')
        receipts.append(r)
        print(f'{folder}/{name} {r["sha256"]} leaves={len(r["strict_leaf_paths"])}',file=sys.stderr,flush=True)
    result=coverage(receipts)
    if result!={22:{'open_paths':[],'whole_first':True}}:
        raise ValueError(f'not a full f22 coverage: {result}')
    print(json.dumps({'key':[7,24],'bound_exponent':2400,'forbidden':[19],'first':22,
                      'whole_first':True,'open_paths':[],'key_claimed':False,'shards_claimed':0,
                      'sources':[{'path':f'{d}/{p}','sha256':r['sha256'],'strict_leaves':len(r['strict_leaf_paths'])} for (d,p),r in zip(ROSTER,receipts)],
                      'seconds':round(perf_counter()-t,3)},indent=2))

if __name__=='__main__':main()
