"""Cold-check newly certified explicit (7,12) residual cells, not projected fibers."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
TREE=HERE.parents[1]/'ProofTreeV22'
sys.path.insert(0,str(TREE))
from Sweep import queue
from Frontier import open_queries
from Verify import verify_summary


def main():
    prefix='7x12.new7.'
    selected={name for _,name in queue((prefix,))}
    queries=open_queries()
    excluded={}
    for path in sorted(HERE.glob('*.tree')):
        name=path.stem
        if name not in selected:
            raise ValueError(f'out-of-scope or already proved cell: {name}')
        q=queries[name]
        if q.key!=(7,12) or q.scope!='residual-cell':
            raise ValueError(f'wrong key or scope: {name}')
        result=verify_summary(q.seed(),path.read_text(encoding='ascii'),collect_open=False)
        if not result.proved:
            raise ValueError(f'not a complete proof: {name}')
        excluded[name]={'closedLeaves':result.closed_leaves,'operators':result.operators}
    if not excluded:
        raise ValueError('no delivered cell certificates')
    print(json.dumps({'key':[7,12],'newCellCertificates':excluded},indent=2,sort_keys=True))


if __name__=='__main__':
    main()
