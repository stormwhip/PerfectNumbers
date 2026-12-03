"""Export a bounded exact-state DAG derivation as a cold-checked native V22 tree."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ExactDag import Index, Key, _seed, verify_summary


def export(index, seed_text, *, max_nodes=200000, max_depth=240):
    if not __debug__ or not 1<=max_nodes<=200000 or not 0<=max_depth<=240:
        raise ValueError('invalid export limits')
    bound,state=_seed(seed_text,index.registry)
    root=Key(bound,state)
    # Minimize unfolded node count, not DAG occurrence count. Each chosen
    # alternative delivers every child in the native rule's original order.
    choices={}; cost={}
    for key in sorted(index.nodes,key=lambda k:-k.rank):
        best=None
        for alt in index.nodes[key]:
            if any(child.rank<=key.rank for child in alt.children):
                raise ValueError('non-monotone export edge')
            if alt.row==('open',) or not all(child in cost for child in alt.children):
                continue
            n=1+sum(cost[child] for child in alt.children)
            if n>max_nodes:continue
            candidate=(n,alt.row,alt)
            if best is None or candidate[:2]<best[:2]:best=candidate
        if best is not None:
            cost[key]=best[0]; choices[key]=best[2]
    if root not in choices:
        raise ValueError('no complete bounded derivation for the exact requested seed')
    out=['V22CERT1']; stack=[(root,0)]
    while stack:
        key,depth=stack.pop()
        if depth>max_depth:
            raise ValueError('export depth limit')
        alt=choices[key]
        out.append(' '.join(alt.row))
        stack.extend((child,depth+1) for child in reversed(alt.children))
    if len(out)-1!=cost[root]:
        raise ValueError('export size differs from unfold count')
    text='\n'.join(out)+'\n'
    proof=verify_summary(seed_text,text,registry=index.registry,collect_open=False)
    if not proof.proved or proof.open_leaves:
        raise ValueError('export not proved by native V22 verifier')
    return text,proof
