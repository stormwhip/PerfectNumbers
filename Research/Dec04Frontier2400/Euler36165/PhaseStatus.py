"""Inspect sealed exact alpha165 batch receipts; does not replay proof trees."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import HERE,batches


def main():
    assert __debug__
    bs=batches(); active=set(); covered=set(); open_=[]; by_batch=[]
    for i,cells in enumerate(bs,1):
        p=HERE/'Receipts'/f'Batch{i}.json'
        if not p.is_file(): continue
        d=json.loads(p.read_bytes())
        chosen={tuple(c) for c in d['requested']}
        verified={tuple(c['cell']) for c in d['verified']}
        pending={tuple(c) for c in d['still_open']}
        assert d['batch']==i and chosen==set(cells) and not (active&chosen)
        assert not (verified&pending) and verified|pending==chosen
        assert len(verified)==len(d['verified']) and len(pending)==len(d['still_open'])
        active|=chosen; covered|=verified; open_.extend(sorted(pending))
        by_batch.append([i,len(verified),len(pending)])
    all_=set().union(*bs)
    result={'sealed_batches':by_batch,'verified':len(covered),'sealed_batch_gaps':open_,
            'not_in_any_sealed_batch':len(all_-active),
            'remaining_by_height':{h:sum(c[0]==h for c in all_-covered) for h in (102,108)}}
    print(json.dumps(result,separators=(',',':')))


if __name__=='__main__': main()
