"""Rank certified owner splits, then graft only closed, cold-checked V22 leaves into h78."""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import subprocess
import sys
from time import monotonic
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Check import native_seed
from Domain import BASE,E,O,R,registry,seed
from Prefix import open_prefixes

PARENT_HASH='ef05d3c5b4deeea973408485b094deb3c7a2b5d45c10190d3a551b60b26cdbf4'
PARENT=Path(__file__).resolve().parent/'Packets/H78OwnersHigh.json'


def run(hints, native, hint_path, allow_path, scratch, seconds, nodes, leaf_seconds, calls, levels, work):
    rg=registry()
    official=seed(78)
    O.owner_registry=lambda:rg
    warm=sorted(p for p in set(O.primes(3000))|set(hints)|set(BASE) if rg(p))
    raw=PARENT.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==PARENT_HASH
    tree=json.loads(raw)['tree']
    stats=Counter()
    start=monotonic()
    @cache
    def describe(items):
        rows=dict(items)
        X,out,D=E.state(rows)
        ps=tuple(p for p in warm if D%p==0)
        odd=tuple(p for p in ps if R.C.valuation(D,p)%2)
        eu=1 if any(e%2 for e in rows.values()) else max([1,*[p for p in odd if p%4==1]])
        return ps,odd,X*D*prod(odd)//eu
    def choices(rows):
        ps,_,_=describe(tuple(rows.items()))
        # Include T's mandatory second owner, and up to three large authenticated
        # outputs; also consider small owners with the strongest abundance gain.
        candidates=set(ps[:6])|set(ps[-8:])|(set(BASE)&set(ps))
        opts=[]
        for p in candidates:
            es=E.split(rows,p)
            if not es:
                return [(0,0,0,p,es)]
            masses=[describe(tuple({**rows,p:e}.items()))[-1] for e in es]
            remain=[n for n in masses if n<=R.B]
            opts.append((len(remain),-min(masses).bit_length(),len(es),p,es))
        return sorted(opts)
    prefixes=sorted(open_prefixes(tree),key=lambda pref:describe(tuple({**official,**dict(pref)}.items()))[-1],reverse=True)
    ranked={}
    for pref in prefixes:
        ops=choices({**official,**dict(pref)})
        ranked[pref]=ops
        print(json.dumps({'prefix':pref,'odd_floor':len(str(describe(tuple({**official,**dict(pref)}.items()))[-1]))-1,'best':[{'p':p,'live':a,'exponents':es} for a,b,c,p,es in ops[:3]]}),flush=True)
    if not native:
        return tree
    # Time is charged from the start of actual graft work, not from ranking.
    start=monotonic()
    def stock(rows):
        if stats['attempts']>=calls or monotonic()-start>=seconds:
            return None
        stats['attempts']+=1
        st=native_seed(rows)
        work.joinpath('Seed.txt').write_text(st,encoding='ascii')
        cmd=[*native,scratch+'/Seed.txt',scratch+'/Tree.txt','--seconds',str(leaf_seconds),'--nodes',str(nodes),'--depth','55','--trial','3000','--price','--forest','12','--adaptive','--propagate','--blocks','--hints',hint_path,'--prime-candidates',allow_path]
        try:
            p=subprocess.run(cmd,capture_output=True,timeout=min(leaf_seconds+4,max(1,seconds-(monotonic()-start))))
        except subprocess.TimeoutExpired:
            stats['timeouts']+=1
            return None
        if p.returncode not in (0,3):
            raise RuntimeError((p.returncode,p.stderr[-400:].decode(errors='replace')))
        if p.returncode==3:
            return None
        text=work.joinpath('Tree.txt').read_text(encoding='ascii')
        assert len(text)<=1_500_000
        s=R.Verify.verify_summary(st,text,registry=rg,collect_open=False)
        assert s.proved
        stats['native']+=1
        return ['stock',text]
    def improve(rows,depth,ops=None):
        _,odd,n=describe(tuple(rows.items()))
        if n>R.B:
            stats['odd']+=1
            return ['odd',list(odd)]
        if monotonic()-start>=seconds or stats['attempts']>=calls:
            return ['open']
        if ops is None:
            ops=choices(rows) if depth else []
        if ops and ops[0][0]==0:
            _,_,_,p,es=ops[0]
            return ['split',p,{str(e):improve({**rows,p:e},0) for e in es}]
        v=stock(rows)
        if v is not None:
            return v
        if depth and ops and monotonic()-start<seconds and stats['attempts']<calls:
            _,_,_,p,es=ops[0]
            kids={}
            for e in sorted(es,key=lambda e:describe(tuple({**rows,p:e}.items()))[-1],reverse=True):
                kids[str(e)]=improve({**rows,p:e},depth-1)
            return ['split',p,kids]
        return ['open']
    def graft(t,pref,replacement):
        if not pref:
            assert t==['open']
            t[:]=replacement
        else:
            p,e=pref[0]
            assert t[:2]==['split',p]
            graft(t[2][str(e)],pref[1:],replacement)
    for pref in prefixes:
        replacement=improve({**official,**dict(pref)},levels,ranked[pref])
        graft(tree,pref,replacement)
        print(json.dumps({'done_prefix':pref,'replacement':replacement[0],'stats':dict(stats)}),flush=True)
    return tree


if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--hints',type=Path,action='append',default=[])
    cli.add_argument('--native',help='engine path on WSL')
    cli.add_argument('--hint-path')
    cli.add_argument('--allow-path')
    cli.add_argument('--scratch-wsl')
    cli.add_argument('--scratch',type=Path)
    cli.add_argument('--seconds',type=int,default=150)
    cli.add_argument('--leaf-seconds',type=int,default=3)
    cli.add_argument('--nodes',type=int,default=2000)
    cli.add_argument('--calls',type=int,default=40)
    cli.add_argument('--levels',type=int,default=2)
    cli.add_argument('--output',type=Path)
    a=cli.parse_args()
    hints=set()
    for p in a.hints:
        text=p.read_text(encoding='ascii')
        hints.update(int(n) for n in (json.loads(text) if p.suffix=='.json' else text.split()) if str(n).isdecimal())
    assert not a.native or all((a.hint_path,a.allow_path,a.scratch,a.scratch_wsl,a.output))
    if a.scratch:
        a.scratch.mkdir(parents=True,exist_ok=True)
    native=['wsl','-d','Ubuntu','--',a.native] if a.native else None
    tree=run(hints,native,a.hint_path,a.allow_path,a.scratch_wsl,a.seconds,a.nodes,a.leaf_seconds,a.calls,a.levels,a.scratch)
    if a.output:
        a.output.write_text(json.dumps({'h':78,'tree':tree},separators=(',',':'))+'\n',encoding='ascii')
