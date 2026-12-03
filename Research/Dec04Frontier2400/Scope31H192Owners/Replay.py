"""Read-only exhaustive transfer of published named roots across frozen h192 cells."""
import json,runpy,sys
from functools import cache
from hashlib import sha256
from pathlib import Path
H=Path(__file__).resolve().parent
U=runpy.run_path(str(H.parent/'Scope31H192'/'Replay.py'))
F,V,C,B,req,floor,independent=(U[k] for k in ('F','V','C','B','req','floor','exact_absence_bound'))


def read(p):
    raw=p.read_bytes().replace(b'\r\n',b'\n');return json.loads(raw),sha256(raw).hexdigest()


@cache
def prime(q):return V['prime64'](q)


def replay(edge=(1072825811,83341)):
    prior,h0=read(H.parent/'Scope31H192'/'Receipt.json')
    req(prior==U['replay'](),'inherited receipt drift')
    remaining=prior['h192']['remaining_v3']
    hist,_=read(F/'certs'/'NewRoots312.json'); ent=hist['firsts']['192']
    k=V['Key'](192,ent['roots'],ent['lambdas']); cells={j:(l,d) for j,l,d in k.candidates()}
    factors,h1=read(F/'Factor312.json'); hashes={'Factor312.json':h1}; by_index={}
    for e,row in factors['192'].items():
        by_index.setdefault(int(e),set()).update(int(q) for field in ('found','oddfound','zfound') for q in row[field])
    for label in ('Find2.json','Find4.json'):
        d,hashes[label]=read(F/label)
        for key,row in d.items():
            h,e=map(int,key.split(':'))
            if h==192:by_index.setdefault(e,set()).update(int(q) for q in row['found'])
    bank=set()
    for e,ps in by_index.items():
        for q in ps:
            req(e in cells and 2<q<2**64 and prime(q) and cells[e][1]%q==0,'bad source root evidence')
            bank.add(q)
    bank.update([U['A'],U['Q'],*(q for row in U['EXTRA'].values() for q in row)])
    details={}; closed=[]; had_direct=transferred=0
    for e in remaining:
        l,d=cells[e]; rs=sorted(q for q in bank if d%q==0)
        source=by_index.get(e,set()); had_direct+=bool(source);transferred+=bool(set(rs)-source)
        if not rs:continue
        rows=[(31,2),(331,192),(3,e)]; s=C.State(rows)
        req(not s.conflict and s.base==l and s.D==d and s.bad==U['BAD'],'exact scope mismatch')
        C.validate_forest(s,rs,[],64,prime)
        a=C.Forest(s,rs,[],64).lower()[0]
        req(a==independent(rows,rs,[],64,s.bad,B),'forest recurrence disagreement')
        strict=a>B
        if strict:closed.append(e)
        details[str(e)]={'roots':[[q,V['val'](d,q)] for q in rs],'floor':floor(a),'strict':strict}
    req(not closed,'unexpected additional root-only closure')
    e=1388; rt=[q for q,_ in details[str(e)]['roots']]
    req(e in remaining and details[str(e)]['floor']==2397,'target or baseline drift')
    rows=[(31,2),(331,192),(3,e)]; s=C.State(rows)
    child,owner=edge
    req(owner in rt and 2<child<2**64 and child not in rt and child not in s.bad and child not in s.rows
        and prime(child) and s.D%child!=0 and C.sigma(owner,6)%child==0,'invalid targeted owner edge')
    es=[list(edge)]; C.validate_forest(s,rt,es,64,prime)
    f=C.Forest(s,rt,es,64,record=True); a,mode=f.lower()
    req(a==independent(rows,rt,es,64,s.bad,B) and a>B,'targeted forest does not strictly beat cap')
    old,_=read(F/'Close.json'); prev=old[f'192:{e}']
    _,_,ks=k.pieces(e,cells[e][1]); ext=set(map(int,prev['factors']))
    req(prev['src'] in ('frozen','plain') and all(q in rt for q in ext),'unexpected published baseline atoms')
    earlier=cells[e][0]*max(k.h0(e,cells[e][1],ks|ext),k.em47(e))
    req(floor(earlier)==prev['best10'],'published baseline does not reproduce')
    target={'v3':e,'edge_child_owner':list(edge),'published_same_scope_floor':floor(earlier),
            'root_only_floor':details[str(e)]['floor'],'strict_floor':floor(a),'strict_over_cap':a>B,
            'binding_emission_exponent':6,'binding_emission_valuation':V['val'](C.sigma(owner,6),child),
            'euler_root':mode,'minimizers':[[q,j] for q,j,_ in f.witness(mode)]}
    closed.append(e)
    residue=sorted(set(remaining)-set(closed))
    return {'key':[31,2],'h':192,'prior_sha256':h0,'source_sha256':hashes,'bank_primes':len(bank),
            'prior_open':len(remaining),'with_direct_labels':had_direct,'with_transfer':transferred,
            'with_any_labels':len(details),'root_only_strict':[],'targeted':target,'new_exact_closed':closed,'remaining':residue,
            'forests':details,'whole_first_closed':False,'keys_claimed':0,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    d=replay(); req(d==read(H/'Receipt.json')[0],'pinned replay differs');
    print(json.dumps({k:v for k,v in d.items() if k not in ('forests','remaining')},indent=2))

if __name__=='__main__':main()
