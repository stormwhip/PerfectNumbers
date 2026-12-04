"""Cold closure h26 P10: exact titled abundance and fixed Euler leaves."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26Nested import check,abound,P
from H26Euler import setup,price


def run():
    assert __debug__
    parent,hs,b,s=check(10);assert s['spectrum']==[1,2,4,5] and s['first_unaffordable']==11
    cut=[]
    for e in [2,4,5]:
        q,_=abound({**parent,b:e},hs);assert q>2;cut.append(e)
    B,rows,h,_=setup();assert B==b and rows=={**parent,b:1}
    z=price(rows,h);assert z['closed'] and z['why']=='fixed_euler' and z['floor']==2508
    return dict(scope=[12,26,P,10],split=s,abundance_closed=cut,fixed_euler={1:z['floor']},remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check']
    print(json.dumps(run()),flush=True)
