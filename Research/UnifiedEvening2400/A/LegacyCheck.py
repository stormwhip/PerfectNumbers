"""Replay an exact older cross-target sample without the large 432 forest computation."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
def run():
    import Check,chain,leak,flow_cost,returns223
    Check.run()
    from StructureCheck import check
    check()
    from extend import solve
    table=[json.loads(z) for z in (here/'extend.jsonl').read_text(encoding='utf-8-sig').splitlines()];assert len(table)==5
    for i,r in enumerate(table):assert solve(i)==r
    from extra_forest import transfer,packet,ck
    assert [ck.floor10(transfer(packet['branches'][4],[(p,222)])) for p in [3,5,7,11,13]]==[2522,2620,2686,2772,2646]
    from pivot import trial
    assert trial(4,629311)==json.loads((here/'pivot629311.json').read_bytes())
if __name__=='__main__':run();print('PASS 19,222 mathematical and forest subclaims',flush=True)
