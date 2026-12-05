"""Automatic bounded candidate selection and forest growth for LowTwo; discovery only."""
import argparse
import json
from pathlib import Path
from subprocess import run
import sys
from time import perf_counter

from LowTwo import B, C, HERE, derive, inventory, verify, child_domain
R3 = HERE.parent / 'Round3'
sys.path.insert(0, str(R3))
from SevenSearch import Trial, read, store

GP = '/home/storm/opt/p19-tools/usr/bin/gp'


def score(st, forest, record=False):
    f = C.Forest(st, forest['roots'], forest['owners'], forest['head'], record=record)
    v, mark = f.lower()
    return v, f if record else None, mark


def grow(trial, rows, bans, prior, seconds):
    st = C.State(rows, absent=bans[1:]); a = trial.a
    t = perf_counter()
    rt, ed = trial.seed(rows, st, prior, True)
    forest = {'roots':rt, 'owners':ed, 'head':a.head}
    seen = set(rt) | {p for p,z in ed} | set(st.rows) | set(bans) | {2}
    best, best_v = None, 0
    if prior:
        try:
            C.validate_forest(st,prior['roots'],prior['owners'],prior['head'],trial.primehint)
        except ValueError:
            pass
        else:
            best, best_v = prior, score(st,prior)[0]
    tested = set()
    stalled = False
    for _ in range(a.rounds+1):
        v, f, mark = score(st,forest,True)
        if v > best_v:
            best, best_v = {'roots':rt[:], 'owners':ed[:], 'head':a.head}, v
        if v>B or perf_counter()-t>=seconds or len(tested)>=a.witnesses:
            break
        added = False
        for z,e,c in sorted(f.witness(mark), key=lambda w:(-w[2],w[0])):
            exps = ([e] if c>1 else []) + ([e+2*k for k in range(1,a.lookahead+1)] if stalled else [])
            for h in exps:
                if (z,h) in tested or z.bit_length()*h>a.witness_bits or not st.possible(z,h,1):
                    continue
                if perf_counter()-t>=seconds or len(tested)>=a.witnesses:
                    break
                tested.add((z,h))
                for p in sorted(trial.factors(z,h)-seen):
                    seen.add(p)
                    if st.D%p==0:
                        rt.append(p)
                    else:
                        ed.append([p,z])
                    added = True
        if not added:
            if stalled:
                break
            stalled = True
    return dict(forest=best, floor=len(str(best_v))-1, strict_hint=best_v>B, witnesses=len(tested), seconds=round(perf_counter()-t,3))


def select(trial, rows, bans, root_candidates, max_axes=5):
    st = C.State(rows, absent=bans[1:])
    # Exact required divisor first, then exact compatibility ranking. Discovery
    # allows probable primes; the cold verifier requires a prime certificate.
    qlist = sorted(set(root_candidates),reverse=True)[:max_axes]
    ranked=[]
    for q in qlist:
        assert st.D%q==0
        kids, tail = child_domain(rows,bans,q)
        ranked.append((len(kids),-q,kids,tail))
    return sorted(ranked)


class FreshTrial(Trial):
    def visit(self, node):
        # Do not import inherited proof labels, edges, or ECPP certificates.
        pass


def discover(a):
    src = read(R3/'SevenTrialF2.json') if not a.fresh else None
    if a.fresh:
        from LowTwo import FIRST, BASE, P
        ds, tail = child_domain(FIRST, BASE, P)
        old = {'open': list(map(int,ds))}
        prior = {'cases':{}}
        cfg = argparse.Namespace(tag='Unused', donors=False, no_bank=True, factor_source=[],
                                 edges=750, prime_bits=1500)
    else:
        old, ds, tail = inventory()
        prior = src['records']['2']['split']
        assert (prior['domain'],prior['tail'])==(list(map(int,ds)),tail)
        cfg = argparse.Namespace(**src['config'])
        cfg.factor_source = sorted(R3.glob('SevenFactors*.json')) + [R3/'SevenSharedFactors.json']
        cfg.factor_source += sorted((HERE.parent/'Round4').glob('MidSevenFactors.json'))
    cachepath = HERE/'LowTwoFactors.json'
    if cachepath.exists() and not a.fresh:
        cfg.factor_source += [cachepath]
    cfg.limit = a.limit; cfg.bits=1450; cfg.witnesses=380; cfg.rounds=68; cfg.witness_bits=2000
    cfg.resume=False; cfg.preserve=True; cfg.lookahead=3; cfg.head=a.head
    trial = (FreshTrial if a.fresh else Trial)(cfg)
    dest = HERE/('LowTwoFreshTrial.json' if a.fresh else 'LowTwoTrial.json')
    out = read(dest) if dest.exists() else {'direct':{},'nested':{}}
    cases=[]
    for g in old['open']:
        rows = ds[str(g)]; bans, local = derive(rows)
        if local['reason']:
            print(g,local,flush=True); continue
        st = C.State(rows, absent=bans[1:]); orig = prior['cases'].get(str(g),{})
        previous = out['direct'].get(str(g),{}).get('forest') or orig.get('forest')
        rt, ed = trial.seed(rows,st,previous,True)
        forest = {'roots':rt,'owners':ed,'head':cfg.head}
        v = score(st,forest)[0]
        if previous:
            try:
                C.validate_forest(st,previous['roots'],previous['owners'],previous['head'],trial.primehint)
            except ValueError:
                pass
            else:
                u = score(st,previous)[0]
                if u>v: forest,v = previous,u
        axes=select(trial,rows,bans,rt,a.axes)
        cases.append((g,rows,bans,forest,v,axes))
    for g,_,b,f,v,axes in cases:
        n,qq,k,t = axes[0] if axes else (None,None,{},None)
        print(g,'bans',b,'seed',len(str(v))-1,'pivot',-qq if qq else None,'tail',t,'domain',list(k) if n is not None and n<30 else n,flush=True)
    if a.mode=='screen': return
    if a.mode=='direct':
        for g,rows,b,previous,v,axes in sorted(cases,key=lambda r:(-r[4],r[0]))[:a.count]:
            rec = grow(trial,rows,b,previous,a.seconds)
            out['direct'][str(g)] = rec
            print('direct',g,{k:x for k,x in rec.items() if k!='forest'},flush=True)
            store(dest,out)
    else:
        todo=[]
        for g,rows,b,previous,v,axes in cases:
            if not axes or v>B: continue
            n,qq,kids,tail=axes[0]
            if n>a.max_domain: continue
            q=-qq
            for h,rr in kids.items():
                bb, local = derive(rr,b)
                if local['reason']: continue
                todo.append((int(h) not in (2,4), n, -v, g, int(h), q, rr, bb, previous))
        for _,n,_,g,h,q,rr,b,previous in sorted(todo)[:a.count]:
            ls = out['nested'].setdefault(str(g), {'pivot':q,'cases':{}})
            if ls['pivot'] != q: continue
            oldrec = ls['cases'].get(str(h),{})
            rec = grow(trial,rr,b,oldrec.get('forest',previous),a.seconds)
            ls['cases'][str(h)] = rec
            print('nested',g,h,{k:x for k,x in rec.items() if k!='forest'},flush=True)
            store(dest,out)
    # Only cache changed-output factor hints with the trial; inherited inputs stay untouched.
    if not a.fresh:
        store(cachepath,trial.factbook)


def compact(rows, bans, forest, min_block=8):
    st = C.State(rows, absent=bans[1:])
    head = forest['head']
    rt, ed = forest['roots'][:], forest['owners'][:]

    def trim(roots, edges):
        live=set(roots); kept=[]
        for p,z in edges:
            if z in live:
                kept.append([p,z]); live.add(p)
        return kept

    def strict(roots, edges):
        return C.Forest(st,roots,edges,head).lower()[0]>B

    assert strict(rt,ed)
    for q in sorted(rt,key=lambda q:(q<2**64,-q)):
        roots=[p for p in rt if p!=q]; edges=trim(roots,ed)
        if strict(roots,edges): rt,ed=roots,edges
    width=max(min_block,len(ed)//2)
    while width>=min_block:
        i=0
        while i<len(ed):
            candidate=trim(rt,ed[:i]+ed[i+width:])
            if strict(rt,candidate): ed=candidate
            else: i+=width
        width//=2
    return {'roots':rt,'owners':ed,'head':head}


def pack(a):
    obj = read(HERE/('LowTwoFreshTrial.json' if a.fresh else 'LowTwoTrial.json'))
    inherited, ds, _ = inventory()
    out_prefix = 'LowTwoFresh' if a.fresh else 'LowTwo'
    direct_only = HERE/'LowTwoPacket.json'
    prior_packet = read(direct_only) if direct_only.exists() and not a.fresh else {'cases':{},'ecpp':{}}
    cases = {g:node for g,node in prior_packet['cases'].items() if 'head' in node}
    for g, rec in obj['direct'].items():
        if rec['strict_hint'] and g not in cases and int(g) in inherited['open']:
            b, local = derive(ds[g]); assert not local['reason']
            cases[g] = compact(ds[g], b, rec['forest'])
            print('pack direct',g, len(cases[g]['roots']),len(cases[g]['owners']),flush=True)
    for g, branch in obj['nested'].items():
        if g in cases: continue
        b, local = derive(ds[g]); assert not local['reason']
        kids, _ = child_domain(ds[g],b,branch['pivot'])
        leaves={}
        for h, rec in branch['cases'].items():
            if rec['strict_hint']:
                bb, local = derive(kids[h],b); assert not local['reason']
                leaves[h] = compact(kids[h],bb,rec['forest'])
                print('pack nested',g,h,len(leaves[h]['roots']),len(leaves[h]['owners']),flush=True)
        if leaves or not kids:
            cases[g] = {'pivot':branch['pivot'],'cases':leaves}
    needed=set()
    def subjects(node):
        if 'pivot' in node:
            needed.add(node['pivot'])
            for child in node['cases'].values(): subjects(child)
        else:
            needed.update(node['roots']); needed.update(p for p,z in node['owners'])
    for node in cases.values(): subjects(node)
    needed={p for p in needed if p>=2**64}
    book={}
    book.update({s:c for s,c in prior_packet['ecpp'].items() if int(s) in needed})
    borrowed = () if a.fresh else (R3,HERE.parent/'Round4', HERE.parent/'Round5', HERE.parents[1]/'Dec04Frontier2400/Root724')
    for folder in borrowed:
        for fp in folder.glob('*.json'):
            dat=read(fp)
            if isinstance(dat,dict) and isinstance(dat.get('ecpp'),dict):
                book.update({s:c for s,c in dat['ecpp'].items() if int(s) in needed})
    missing=sorted(needed-set(map(int,book)))
    for i in range(0,len(missing),12):
        batch=missing[i:i+12]
        command='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in batch)
        cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input=command,capture_output=True,text=True,timeout=150,check=True)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]
        assert [c[0][0] for c in chains]==batch
        book.update({str(c[0][0]):c for c in chains})
    path=HERE/f'{out_prefix}Packet.json'
    pending=HERE/f'{out_prefix}Pending.json'
    store(pending,{'key':[7,24],'first':2,'cases':cases,'ecpp':book})
    receipt=verify(pending)
    pending.replace(path)
    store(HERE/f'{out_prefix}Receipt.json',receipt)
    print('closed',receipt['new_closed'],'remaining',receipt['remaining'],'certified subjects',len(book),flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['screen','direct','nested','pack'])
    p.add_argument('--limit',type=int,default=5500)
    p.add_argument('--head',type=int,default=64)
    p.add_argument('--seconds',type=float,default=8)
    p.add_argument('--count',type=int,default=26)
    p.add_argument('--axes',type=int,default=5)
    p.add_argument('--max-domain',type=int,default=35)
    p.add_argument('--fresh',action='store_true',help='disable donor labels, factor banks, and inherited trials')
    a=p.parse_args()
    pack(a) if a.mode=='pack' else discover(a)
