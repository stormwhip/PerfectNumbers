"""Standalone whole-cell cold composition for f12/h54 (no aggregate replay)."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H54Tight import check as prefix
from H54Final import L,M,J,check as suffix


def check():
    assert __debug__
    a=prefix()
    assert a['f']==12 and a['h']==54 and not a['whole_cell'] and a['remaining']==[[2,2]]
    assert a['primary']['owner']==L and a['secondary']['owner']==M
    pd=set(a['primary']['spectrum']);sd=set(a['secondary']['spectrum'])
    pclosed=set(a['primary_closed']);sclosed=set(a['secondary_closed'])
    assert len(pclosed)==len(a['primary_closed']) and len(sclosed)==len(a['secondary_closed'])
    assert pd==pclosed|{2} and sd==sclosed|{2} and 2 not in pclosed|sclosed
    b=suffix()
    assert b['f']==12 and b['h']==54 and b['path']==[2,2] and b['closed']
    assert b['tertiary']['owner']==J and b['covered']==b['tertiary']['spectrum']
    leaves=sorted({(a,) for a in pclosed}|{(2,b) for b in sclosed}|{(2,2,c) for c in b['covered']})
    assert len(leaves)==30 and all(not (x==y[:len(x)]) for i,x in enumerate(leaves) for y in leaves[i+1:])
    return dict(f=12,h=54,closed=True,primary=a['primary'],secondary=a['secondary'],tertiary=b['tertiary'],covered=leaves,remaining=[])


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--check'])
    print(json.dumps(check()),flush=True)
