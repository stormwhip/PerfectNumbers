"""Exactly three more h192 cells via short conditional owner chains."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
P=H.parent/'Scope31H192Owners'
U=runpy.run_path(str(P/'Replay.py'))
C,B,V,req,floor,read,prime,independent,F=(U[k] for k in
    ('C','B','V','req','floor','read','prime','independent','F'))
ROWS={1470:((26479,52957,1),(7539397,26479,2)),
      1320:((4946686368311173,70332683,2),(2473343184155587,4946686368311173,1)),
      1370:((43,6482089,6),(16465961,6482089,6),(5,176540143789,1),(2551,176540143789,1),(6920429,176540143789,1))}


def replay(cases=ROWS):
    prev,hs=read(P/'Receipt.json');req(prev==U['replay'](),'inherited ledger drift')
    req(cases.keys()<=ROWS.keys(),'unexpected exact cell')
    old,oh=read(F/'Close.json');hist,_=read(F/'certs'/'NewRoots312.json'); ent=hist['firsts']['192']
    K=V['Key'](192,ent['roots'],ent['lambdas']); cells={e:(x,d) for e,x,d in K.candidates()}
    out={}
    for e,terms in sorted(cases.items()):
        req(e in prev['remaining'],'cell is not an inherited residual')
        rows=[(31,2),(331,192),(3,e)];s=C.State(rows);ll,dd=cells[e]
        req(s.base==ll and s.D==dd,'exact arithmetic drift')
        roots=[q for q,_ in prev['forests'][str(e)]['roots']];pr=set(roots); edges=[];em=[]
        req(all(prime(q) and dd%q==0 for q in roots),'wrong forced roots')
        for child,owner,h in terms:
            n=C.sigma(owner,h)//(1+h%2)
            req(owner in pr and child not in pr and child not in s.rows and child not in s.bad and 2<child<2**64
                and prime(child) and dd%child!=0 and n%child==0,'invalid conditional owner edge')
            pr.add(child);edges.append([child,owner]);em.append([child,owner,h,V['val'](n,child)])
        C.validate_forest(s,roots,edges,64,prime)
        f=C.Forest(s,roots,edges,64,record=True);a,m=f.lower()
        req(a==independent(rows,roots,edges,64,s.bad,B) and a>B,'forest is not strict')
        prior=old[f'192:{e}']; _,_,known=K.pieces(e,dd); rq=set(map(int,prior['factors']))
        req(all(prime(q) and V['val'](dd,q)==1 for q in rq),'invalid prior factors')
        if prior['src'].startswith('euler@'):
            q=int(prior['src'].split('@')[1]); bp=V['closure_bound'](K,e,ll,dd,[q])[0]
            historical=max(floor(bp),ent['bounds_frozen'][str(e)])
        else:
            historical=max(floor(ll*max(K.h0(e,dd,known|rq),K.em47(e))),ent['bounds_frozen'][str(e)])
        out[str(e)]={'roots':roots,'owner_emission_checks':em,'root_only_floor':prev['forests'][str(e)]['floor'],
                     'reproduced_historical_floor':historical,'historical_ledger_reported_floor':prior['best10'],
                     'strict_floor':floor(a),'minimizers':[[q,j] for q,j,_ in f.witness(m)]}
    rem=sorted(set(prev['remaining'])-set(cases))
    return {'key':[31,2],'h':192,'prior_sha256':hs,'historical_comparison_sha256':oh,'old_open':len(prev['remaining']),
            'closed':sorted(cases),'remaining':rem,'leaves':out,'whole_first_closed':False,'keys_claimed':0,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=replay();req(r==read(H/'Receipt.json')[0],'pinned replay differs');print(json.dumps({k:v for k,v in r.items() if k!='remaining'},indent=2))

if __name__=='__main__':main()
