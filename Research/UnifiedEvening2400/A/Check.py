"""Compare complete regenerated finite tables to receipts; standard library. --long: forest tables."""
from pathlib import Path
import sys,json,math
h=Path(__file__).resolve().parent;sys.path.insert(0,str(h))
from verify import rows,row,pure,extra223
import layers,mixed,odd_leak

def load(name):return json.loads((h/name).read_text(encoding='utf-8-sig'))
def lines(name):return [json.loads(z) for z in (h/name).read_text(encoding='utf-8-sig').splitlines()]
def run():
    assert __debug__
    r=load('receipt.json');assert r.pop('extra223')==extra223()
    for rr in rows:
        t,_,_,_,_,c=row(*rr);assert r[str(rr)]==dict(cap=c,all_odd_pure_integer_solutions=pure(t,c));assert {str(k):v for k,v in layers.solve(rr).items()}==load('layers.json')[str(rr)]
    m=load('mixed.json');assert m['W_max']==10000
    for rr,rec in zip((rows[1],rows[-1]),lines('odd_leak.jsonl')):
        assert list(rr)==rec[0] and {str(k):v for k,v in odd_leak.solve(rr).items()}==rec[1];hits=mixed.solve(rr,10000)
        for ss in rows:
            if ss[2]!=rr[2]:continue
            c=row(*ss)[-1];assert [z for z in hits if all(a<=b for a,b in zip(z[3:],c))]==m['rows'][str(ss)]
    if '--long' in sys.argv:
        from extend import solve
        from pivot import trial
        for i,rec in enumerate(lines('extend.jsonl')):assert solve(i)==rec
        assert trial(4,629311)==load('pivot629311.json')==load('pivot-check.json')
    print('PASS complete regeneration','including both forest recurrences' if '--long' in sys.argv else '(without forests)')
if __name__=='__main__':run()
