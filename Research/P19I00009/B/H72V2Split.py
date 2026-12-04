"""Bounded generic exact cuts after splitting a compulsory h72/v2 owner."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V6Roles import authenticated_two
from Domain import E,O,R
from Linear import cost

Q=40043070799

def prepare():
    assert __debug__
    rows,targets,owners,_=authenticated_two()
    D=E.state(rows)[2]
    assert Q in owners and O.owner_registry()(Q) and R.C.valuation(D,Q)==1
    heights=E.split(rows,Q)
    assert heights==list(range(2,33,2))
    return rows,targets,owners,heights

def main():
    rows,targets,owners,heights=prepare()
    print(json.dumps(dict(owner=Q,spectrum=heights)),flush=True)
    closed=[]
    order=sorted((h for h in heights if h>=4),reverse=True)[:3]
    for h in order:
        fixed={**rows,Q:h};D=E.state(fixed)[2]
        hints=tuple(q for q in owners if D%q==0)
        ans=cost(fixed,targets,hints)
        proved=ans is not None and min(ans)>R.B
        print(json.dumps(dict(height=h,closed=proved,floors=None if ans is None else [len(str(int(a)))-1 for a in ans])),flush=True)
        if proved:closed.append(h)
    assert sorted(closed)==[28,30]
    print(json.dumps(dict(verified=sorted(closed),open=sorted(set(heights)-set(closed)))),flush=True)

if __name__=='__main__':main()
